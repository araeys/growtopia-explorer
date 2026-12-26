/* Growtopia's render photos come without CORS headers, so the browser can't save or
   read them directly. This hands over one photo, and only from that image server. */
const RENDER_ROOT = 'https://s3.amazonaws.com/world.growtopiagame.com/';

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  if (req.method === 'OPTIONS') return res.status(200).end();

  const { world, url } = req.query;
  const requested = String(world || (String(url || '').startsWith(RENDER_ROOT) ? url.slice(RENDER_ROOT.length) : ''));
  const name = requested.toLowerCase().replace(/\.png$/, '');
  if (!/^[a-z0-9]{1,24}$/.test(name)) {
    return res.status(400).json({ error: 'Send ?world=NAME, letters and numbers only' });
  }

  try {
    const response = await fetch(`${RENDER_ROOT}${name}.png`);
    if (!response.ok) return res.status(404).json({ error: `${name.toUpperCase()} has no render yet` });
    res.setHeader('Content-Type', 'image/png');
    res.setHeader('Cache-Control', 'public, max-age=3600, s-maxage=3600');
    return res.status(200).send(Buffer.from(await response.arrayBuffer()));
  } catch (error) {
    return res.status(502).json({ error: error.message });
  }
}
