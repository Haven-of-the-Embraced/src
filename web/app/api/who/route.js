import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export async function GET() {
  try {
    const filePath =
      process.env.WEB_WHO_PATH ||
      path.resolve(process.cwd(), '../data/web_who.json');

    if (!fs.existsSync(filePath)) {
      return NextResponse.json({ error: 'Who list not available yet.', players: [] }, { status: 404 });
    }

    const fileContent = fs.readFileSync(filePath, 'utf8');
    const players = JSON.parse(fileContent);

    return NextResponse.json({ players });
  } catch (error) {
    console.error('Error reading web_who.json:', error);
    return NextResponse.json({ error: 'Internal server error', players: [] }, { status: 500 });
  }
}
