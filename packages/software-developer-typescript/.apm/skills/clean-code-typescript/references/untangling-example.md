# Untangling a module, step by step

One function of 16 lines, and the five small files that replace it. The five files compile with
the tsconfig of the guide. `assets/eslint.config.mjs` reports dozens of problems in the first version
and none in the second.

## Before

```ts
// sync.ts
export const makeSync = (api: any, db: any, log?: any) => async (ids: string[], opts: any = {}) => {
  const res: any = {};
  await Promise.all(
    ids.map(async (i) => {
      const r = await api.get('/customers/' + i).then((x: any) => x.data).catch(() => null);
      if (r) {
        const o = r.orders.filter((x: any) => x.s !== 'X' && (!opts.from || x.d >= opts.from));
        const t = o.reduce((a: number, b: any) => a + b.l.reduce((c: number, d: any) => c + d.p * d.q, 0), 0);
        res[i] = t > 100000 ? 'gold' : t > 20000 ? 'silver' : 'basic';
        db.save({ ...r, tier: res[i] } as any);
        log && log(`${i}: ${res[i]}`);
      } else res[i] = null;
    }),
  );
  return res;
};
```

The number of lines is not the problem. The reader must decode `s`, `d`, `l`, `p`, `q`, `t` and `res`,
follow functions four levels deep, and guess what is behind each `any`. And three facts are invisible:

- `.catch(() => null)` reports each network failure as "this customer does not exist".
- Nobody awaits `db.save`, so a failed save is lost.
- The rule that matters, who gets which tier, cannot be tested without an API and a database.

## The steps

1. **Pin the behaviour with tests** before you move anything.
2. **Name the data.** Find out what each short field means, and write the interfaces: `Order`, `OrderLine`,
   `Customer`. Most of the confusion ends here.
3. **Take the rule out.** The calculation becomes plain functions over those types, with no `async`.
4. **Put the wire format in an adapter.** `s`, `d`, `l`, `p` and `q` exist in one file, next to the schema
   that checks them.
5. **Replace the closure with a class.** What `makeSync` captured becomes the constructor.
6. **Give each outcome a name.** A union replaces "`null` means that something went wrong". Both of its
   outcomes are normal. A real failure, such as an API that does not answer, throws.

Steps 2 to 5 keep the behaviour. **Report a bug that you find on the way, and fix it in a separate change.**
The version below includes two such fixes: only a 404 is "not found", and the save is awaited. It also saves
only the tier, and not a full copy of the customer, and it leaves out the optional `log`: the caller can log
the updates that it receives. `opts.from` was optional, and `countOrdersFrom` is not: a caller that wants all
orders must say so with an early date. In a real refactoring, ask before you make such a change.

## After

The names of the domain:

```ts
// order.ts
/** The id of a customer in the customer API. */
export type CustomerId = string & { readonly __brand: 'CustomerId' };

/** One product in an order, with the price at the time of the order. */
export interface OrderLine {
  readonly unitPriceCents: number;
  readonly quantity: number;
}

/** An order of a customer. A cancelled order stays in the list. */
export interface Order {
  readonly placedAt: Date;
  readonly isCancelled: boolean;
  readonly lines: readonly OrderLine[];
}

/** A customer with all orders, also the old ones. */
export interface Customer {
  readonly id: CustomerId;
  readonly orders: readonly Order[];
}
```

The rule, pure and testable with three lines of data:

```ts
// customer_tier.ts
import type { Order } from './order';

/** The service level of a customer. The values are the ones in the database. */
export enum CustomerTier {
  BASIC = 'basic',
  SILVER = 'silver',
  GOLD = 'gold',
}

const SILVER_MINIMUM_CENTS = 20_000;
const GOLD_MINIMUM_CENTS = 100_000;

/** Finds the tier for what the customer spent from `countOrdersFrom` on, without cancelled orders. */
export function assessTier(orders: readonly Order[], countOrdersFrom: Date): CustomerTier {
  const countedOrders = orders.filter((order) => isCounted(order, countOrdersFrom));
  return tierForSpend(sumOrders(countedOrders));
}

function isCounted(order: Order, countOrdersFrom: Date): boolean {
  return !order.isCancelled && order.placedAt >= countOrdersFrom;
}

function sumOrders(orders: readonly Order[]): number {
  let totalCents = 0;
  for (const order of orders) {
    for (const line of order.lines) {
      totalCents += line.unitPriceCents * line.quantity;
    }
  }
  return totalCents;
}

function tierForSpend(spendCents: number): CustomerTier {
  let tier = CustomerTier.BASIC;
  if (spendCents > GOLD_MINIMUM_CENTS) {
    tier = CustomerTier.GOLD;
  } else if (spendCents > SILVER_MINIMUM_CENTS) {
    tier = CustomerTier.SILVER;
  }
  return tier;
}
```

What the use case needs from the outside:

```ts
// ports.ts
import type { CustomerTier } from './customer_tier';
import type { Customer, CustomerId } from './order';

/** Where customers come from. */
export interface CustomerDirectory {
  /** Returns `undefined` if the customer does not exist, and throws if the source does not answer. */
  find(customerId: CustomerId): Promise<Customer | undefined>;
}

/** Keeps the current tier of each customer. */
export interface TierRepository {
  save(customerId: CustomerId, tier: CustomerTier): Promise<void>;
}
```

The use case. It has no rules in it, and it reads as a summary:

```ts
// update_customer_tiers.ts
import { assessTier, type CustomerTier } from './customer_tier';
import type { CustomerId } from './order';
import type { CustomerDirectory, TierRepository } from './ports';

/** What happened to one customer. An unknown customer is normal: the list can be old. */
export type TierUpdate =
  | { readonly kind: 'updated'; readonly customerId: CustomerId; readonly tier: CustomerTier }
  | { readonly kind: 'customerNotFound'; readonly customerId: CustomerId };

/** Calculates the tiers of customers again and saves them. */
export class UpdateCustomerTiers {
  constructor(
    private readonly customers: CustomerDirectory,
    private readonly tiers: TierRepository,
  ) {}

  /** Updates all customers at the same time. Rejects if one read or one save fails. */
  async execute(customerIds: readonly CustomerId[], countOrdersFrom: Date): Promise<TierUpdate[]> {
    return Promise.all(
      customerIds.map((customerId) => this.updateOne(customerId, countOrdersFrom)),
    );
  }

  private async updateOne(customerId: CustomerId, countOrdersFrom: Date): Promise<TierUpdate> {
    const customer = await this.customers.find(customerId);
    let update: TierUpdate = { kind: 'customerNotFound', customerId };

    if (customer !== undefined) {
      const tier = assessTier(customer.orders, countOrdersFrom);
      await this.tiers.save(customerId, tier);
      update = { kind: 'updated', customerId, tier };
    }

    return update;
  }
}
```

The adapter, the only place that knows the short names of the API:

```ts
// http_customer_directory.ts
import { z } from 'zod';
import type { Customer, CustomerId, Order } from './order';
import type { CustomerDirectory } from './ports';

const HTTP_NOT_FOUND = 404;
const CANCELLED_STATUS = 'X';

const orderResponseSchema = z.object({
  d: z.coerce.date(),
  s: z.string(),
  l: z.array(z.object({ p: z.number().int(), q: z.number().int() })),
});
const customerResponseSchema = z.object({ orders: z.array(orderResponseSchema) });

/** Reads customers from the HTTP API. The only place that knows its short field names. */
export class HttpCustomerDirectory implements CustomerDirectory {
  constructor(private readonly baseUrl: string) {}

  async find(customerId: CustomerId): Promise<Customer | undefined> {
    const response = await fetch(`${this.baseUrl}/customers/${customerId}`);
    let customer: Customer | undefined;

    if (response.ok) {
      const body: unknown = await response.json();
      const customerResponse = customerResponseSchema.parse(body);
      customer = { id: customerId, orders: customerResponse.orders.map(toOrder) };
    } else if (response.status !== HTTP_NOT_FOUND) {
      throw new Error(`Customer ${customerId}: the API answered ${response.status}`);
    }

    return customer;
  }
}

function toOrder(orderResponse: z.infer<typeof orderResponseSchema>): Order {
  return {
    placedAt: orderResponse.d,
    isCancelled: orderResponse.s === CANCELLED_STATUS,
    lines: orderResponse.l.map((line) => ({ unitPriceCents: line.p, quantity: line.q })),
  };
}
```

`main.ts` puts it together. `SqlTierRepository` is the second adapter, not shown here:

```ts
const customers = new HttpCustomerDirectory(config.customerApiUrl);
const tiers = new SqlTierRepository(databasePool);
const updateCustomerTiers = new UpdateCustomerTiers(customers, tiers);
```

## Is it too much code?

It is longer, and each part answers one question. For a script that runs one time, one file with these
same functions is enough: keep the names, the types and the separate rule, and leave out the ports and
the class. Never leave out the names.
