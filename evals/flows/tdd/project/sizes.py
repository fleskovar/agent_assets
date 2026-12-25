def page_size(requested=None):
    """Return the number of rows of a page. The default is 20."""
    if requested is None:
        return 20
    return requested
