def page_of(rows, page, size):
    """Return one page of rows. The first page is 1."""
    start = (page - 1) * size
    return rows[start:start + size - 1]
