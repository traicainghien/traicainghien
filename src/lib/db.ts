import { neon } from '@neondatabase/serverless';

type NeonClient = ReturnType<typeof neon>;
let client: NeonClient | null = null;
let schemaPromise: Promise<void> | null = null;

export function hasDatabaseConfiguration(): boolean {
  return Boolean(process.env.DATABASE_URL);
}

export function getDatabase(): NeonClient | null {
  const url = process.env.DATABASE_URL;
  if (!url) return null;
  client ??= neon(url);
  return client;
}

export async function ensureDatabaseSchema(): Promise<boolean> {
  const db = getDatabase();
  if (!db) return false;
  schemaPromise ??= (async () => {
    await db`CREATE TABLE IF NOT EXISTS course_otps (key TEXT PRIMARY KEY, email TEXT NOT NULL, course_slug TEXT NOT NULL, code_hash TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ NOT NULL, attempts INTEGER NOT NULL DEFAULT 0)`;
    await db`CREATE TABLE IF NOT EXISTS course_leads (id TEXT PRIMARY KEY, email TEXT NOT NULL, course_slug TEXT NOT NULL, registered_at TIMESTAMPTZ NOT NULL, ip TEXT, UNIQUE(email, course_slug))`;
    await db`CREATE TABLE IF NOT EXISTS confessions (id TEXT PRIMARY KEY, slug TEXT NOT NULL, mood_tag TEXT NOT NULL, content TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, is_public BOOLEAN NOT NULL, status TEXT NOT NULL, approved_at TIMESTAMPTZ, approved_by TEXT, ai_compassion_reply TEXT, reactions JSONB NOT NULL, card_color_theme TEXT)`;
    await db`CREATE TABLE IF NOT EXISTS confession_contacts (id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, source TEXT NOT NULL, tags JSONB NOT NULL, created_at TIMESTAMPTZ NOT NULL, metadata JSONB)`;
    await db`CREATE TABLE IF NOT EXISTS confession_reactions (confession_id TEXT NOT NULL, reaction_type TEXT NOT NULL, ip_hash TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, PRIMARY KEY (confession_id, reaction_type, ip_hash))`;
    await db`CREATE TABLE IF NOT EXISTS task_logs (id TEXT PRIMARY KEY, timestamp TIMESTAMPTZ NOT NULL, date TEXT NOT NULL, time_str TEXT NOT NULL, task TEXT NOT NULL, channel TEXT NOT NULL, status TEXT NOT NULL, title TEXT, url TEXT, error TEXT, extra_info TEXT)`;
    await db`CREATE TABLE IF NOT EXISTS runtime_documents (key TEXT PRIMARY KEY, payload JSONB NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW())`;
  })().catch((error) => { schemaPromise = null; throw error; });
  await schemaPromise;
  return true;
}

export function resetDatabaseClientForTests(): void {
  client = null;
  schemaPromise = null;
}
