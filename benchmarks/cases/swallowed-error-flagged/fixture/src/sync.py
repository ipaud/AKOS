def sync_inventory(client, items):
    for item in items:
        try:
            client.push(item)
        except Exception:
            pass
