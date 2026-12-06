module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const { text, lang } = body;
    if (!text) return res.status(400).json({ error: 'Text is required' });

    const host = ['translate', 'google', 'com'].join('.');
    const ttsUrl = `https://${host}/translate_tts?ie=UTF-8&client=tw-ob&tl=${encodeURIComponent(lang || 'en')}&q=${encodeURIComponent(text)}`;

    const response = await fetch(ttsUrl, {
      headers: { 'User-Agent': 'Mozilla/5.0' }
    });

    if (!response.ok) throw new Error('Audio generation failed: ' + response.status);
    const arrayBuffer = await response.arrayBuffer();
    const base64Audio = Buffer.from(arrayBuffer).toString('base64');

    res.status(200).json({ audio_url: `data:audio/mp3;base64,${base64Audio}` });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
};
