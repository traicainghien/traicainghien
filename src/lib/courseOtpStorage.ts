import crypto from 'crypto';
import fs from 'fs';
import path from 'path';
import os from 'os';
import { ensureDatabaseSchema, getDatabase } from './db.ts';

export interface OtpRecord { email: string; courseSlug: string; codeHash: string; createdAt: number; expiresAt: number; attempts: number; }
const memoryStore = new Map<string, OtpRecord>();
const TEMP_DIR = path.join(os.tmpdir(), 'tcn_course_otp');

function getStoreKey(email: string, courseSlug: string): string { return `${email.trim().toLowerCase()}_${courseSlug.trim().toLowerCase()}`; }
function hashCode(code: string): string { return crypto.createHash('sha256').update(code).digest('hex'); }
function readLocalRecord(key: string): OtpRecord | null {
  const mem = memoryStore.get(key); if (mem) return mem;
  try { const file = path.join(TEMP_DIR, `${crypto.createHash('md5').update(key).digest('hex')}.json`); if (fs.existsSync(file)) { const data = JSON.parse(fs.readFileSync(file, 'utf-8')) as OtpRecord; memoryStore.set(key, data); return data; } } catch {}
  return null;
}
function writeLocalRecord(key: string, record: OtpRecord): void {
  memoryStore.set(key, record);
  try { if (!fs.existsSync(TEMP_DIR)) fs.mkdirSync(TEMP_DIR, { recursive: true }); fs.writeFileSync(path.join(TEMP_DIR, `${crypto.createHash('md5').update(key).digest('hex')}.json`), JSON.stringify(record), 'utf-8'); } catch {}
}
function deleteLocalRecord(key: string): void {
  memoryStore.delete(key);
  try { const file = path.join(TEMP_DIR, `${crypto.createHash('md5').update(key).digest('hex')}.json`); if (fs.existsSync(file)) fs.unlinkSync(file); } catch {}
}

async function readDatabaseRecord(key: string): Promise<OtpRecord | null> {
  const db = getDatabase(); if (!db) return null; await ensureDatabaseSchema();
  const rows = await db`SELECT email, course_slug, code_hash, EXTRACT(EPOCH FROM created_at) * 1000 AS created_at, EXTRACT(EPOCH FROM expires_at) * 1000 AS expires_at, attempts FROM course_otps WHERE key = ${key}`;
  const row = (rows as unknown as Record<string, unknown>[])[0]; if (!row) return null;
  return { email: String(row.email), courseSlug: String(row.course_slug), codeHash: String(row.code_hash), createdAt: Number(row.created_at), expiresAt: Number(row.expires_at), attempts: Number(row.attempts) };
}
async function writeDatabaseRecord(key: string, record: OtpRecord): Promise<void> {
  const db = getDatabase(); if (!db) return; await ensureDatabaseSchema();
  await db`INSERT INTO course_otps (key, email, course_slug, code_hash, created_at, expires_at, attempts) VALUES (${key}, ${record.email}, ${record.courseSlug}, ${record.codeHash}, TO_TIMESTAMP(${record.createdAt / 1000}), TO_TIMESTAMP(${record.expiresAt / 1000}), ${record.attempts}) ON CONFLICT (key) DO UPDATE SET code_hash = EXCLUDED.code_hash, created_at = EXCLUDED.created_at, expires_at = EXCLUDED.expires_at, attempts = EXCLUDED.attempts`;
}
async function deleteDatabaseRecord(key: string): Promise<void> { const db = getDatabase(); if (!db) return; await ensureDatabaseSchema(); await db`DELETE FROM course_otps WHERE key = ${key}`; }
async function readRecord(key: string): Promise<OtpRecord | null> { return getDatabase() ? readDatabaseRecord(key) : readLocalRecord(key); }
async function writeRecord(key: string, record: OtpRecord): Promise<void> { if (getDatabase()) await writeDatabaseRecord(key, record); else writeLocalRecord(key, record); }
async function deleteRecord(key: string): Promise<void> { if (getDatabase()) await deleteDatabaseRecord(key); else deleteLocalRecord(key); }

export async function generateAndStoreOtp(email: string, courseSlug: string, expiryMinutes = 10) {
  const normEmail = email.trim().toLowerCase(); const key = getStoreKey(normEmail, courseSlug); const now = Date.now(); const existing = await readRecord(key);
  if (existing) { const elapsedSeconds = Math.floor((now - existing.createdAt) / 1000); if (elapsedSeconds < 60) { const remaining = 60 - elapsedSeconds; return { success: false, error: `Vui lòng đợi ${remaining} giây trước khi yêu cầu mã mới.`, retryAfterSeconds: remaining }; } }
  const otpCode = crypto.randomInt(100000, 1000000).toString();
  await writeRecord(key, { email: normEmail, courseSlug, codeHash: hashCode(otpCode), createdAt: now, expiresAt: now + expiryMinutes * 60 * 1000, attempts: 0 });
  return { success: true, otpCode };
}

export async function verifyStoredOtp(email: string, courseSlug: string, inputCode: string) {
  const key = getStoreKey(email, courseSlug); const record = await readRecord(key);
  if (!record) return { valid: false, error: 'Mã xác thực không tồn tại hoặc đã hết hạn.' };
  if (Date.now() > record.expiresAt) { await deleteRecord(key); return { valid: false, error: 'Mã xác thực đã hết hạn. Vui lòng nhận mã mới.' }; }
  if (record.attempts >= 5) { await deleteRecord(key); return { valid: false, error: 'Bạn đã nhập sai quá 5 lần. Vui lòng yêu cầu mã mới.' }; }
  if (hashCode(inputCode.trim()) !== record.codeHash) { record.attempts += 1; await writeRecord(key, record); return { valid: false, error: `Mã không chính xác. Bạn còn ${5 - record.attempts} lần thử.` }; }
  await deleteRecord(key); return { valid: true };
}
