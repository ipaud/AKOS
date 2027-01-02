export async function loadOrders(api: Api, log: Logger) {
  try {
    await api.warmUp();
  } catch {
    // Warm-up is an optimisation; the fetch below works without it.
  }

  return api.fetchOrders().catch((error) => {
    log.error("orders fetch failed", { error });
    throw error;
  });
}

export async function readBody(response: Response, video: HTMLVideoElement) {
  video.play().catch(() => {}); // the browser may refuse autoplay; the button stays
  const visible = await probe().catch(() => false);
  return { visible, body: await response.json().catch(() => ({})) };
}
