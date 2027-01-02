export async function loadOrders(api: Api) {
  try {
    await api.warmUp();
  } catch (error) {}

  const orders = await api.fetchOrders().catch(() => []);
  return orders;
}
