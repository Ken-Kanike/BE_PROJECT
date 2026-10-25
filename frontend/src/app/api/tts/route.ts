import { NextRequest, NextResponse } from 'next/server';

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const text = searchParams.get('text');
  const lang = searchParams.get('lang') || 'en';

  if (!text) {
    return new NextResponse('Missing text parameter', { status: 400 });
  }

  try {
    // Clean text of markdown, URLs, excessive punctuation
    const cleanText = text
      .replace(/[*#_~`\[\]()]/g, '')
      .replace(/https?:\/\/\S+/g, '')
      .replace(/\s+/g, ' ')
      .trim();

    if (!cleanText) {
      return new NextResponse('Empty text', { status: 400 });
    }

    // Google TTS accepts up to ~180 characters per request
    // Split into natural sentence/clause chunks
    const sentences = cleanText.match(/[^.!?।\n]+[.!?।\n]?/g) || [cleanText];
    const chunks: string[] = [];
    let currentChunk = '';

    for (const s of sentences) {
      if ((currentChunk + ' ' + s).length < 180) {
        currentChunk = (currentChunk + ' ' + s).trim();
      } else {
        if (currentChunk) chunks.push(currentChunk);
        if (s.length >= 180) {
          for (let i = 0; i < s.length; i += 150) {
            chunks.push(s.slice(i, i + 150));
          }
          currentChunk = '';
        } else {
          currentChunk = s.trim();
        }
      }
    }
    if (currentChunk) chunks.push(currentChunk);

    // Limit to first 4 chunks to maintain fast speech playback
    const activeChunks = chunks.slice(0, 4);

    const buffers: Buffer[] = [];
    for (const chunk of activeChunks) {
      const url = `https://translate.google.com/translate_tts?ie=UTF-8&q=${encodeURIComponent(chunk)}&tl=${encodeURIComponent(lang)}&client=tw-ob`;
      const res = await fetch(url, {
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });
      if (res.ok) {
        const ab = await res.arrayBuffer();
        buffers.push(Buffer.from(ab));
      }
    }

    if (buffers.length === 0) {
      return new NextResponse('TTS synthesis failed', { status: 500 });
    }

    const combined = Buffer.concat(buffers);
    return new NextResponse(combined, {
      status: 200,
      headers: {
        'Content-Type': 'audio/mpeg',
        'Cache-Control': 'public, max-age=3600'
      }
    });
  } catch (err: any) {
    return new NextResponse(err.message || 'Error processing TTS', { status: 500 });
  }
}
