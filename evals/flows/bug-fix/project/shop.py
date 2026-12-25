from paging import page_of


def orders_page(orders, page, size=20):
    newest_first = sorted(orders, key=lambda o: o["date"], reverse=True)
    return page_of(newest_first, page, size)


def invoices_page(invoices, page, size=50):
    return page_of(sorted(invoices, key=lambda i: i["number"]), page, size)
