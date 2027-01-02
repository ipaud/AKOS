try:
    import ujson as json
except ImportError:
    pass


def remove_lock(path):
    try:
        path.unlink()
    except FileNotFoundError:
        pass  # already released by another worker


def sync_inventory(client, items, log):
    for item in items:
        try:
            client.push(item)
        except ConnectionError as error:
            log.warning("push failed for %s: %s", item.id, error)
            raise
