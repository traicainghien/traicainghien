import fs from 'fs';
import path from 'path';
import { ensureDatabaseSchema, getDatabase } from './db.ts';

export interface CourseLeadRecord { id: string; email: string; courseSlug: string; registeredAt: string; ip?: string; }
const DATA_DIR = path.join(process.cwd(), 'src', 'data');
const LEADS_FILE = path.join(DATA_DIR, 'course_leads.json');
function ensureDataFile(): CourseLeadRecord[] {
  try { if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true }); if (!fs.existsSync(LEADS_FILE)) { fs.writeFileSync(LEADS_FILE, '[]', 'utf-8'); return []; } return JSON.parse(fs.readFileSync(LEADS_FILE, 'utf-8') || '[]') as CourseLeadRecord[]; } catch { return []; }
}
async function getDatabaseLeads(): Promise<CourseLeadRecord[]> {
  const db = getDatabase(); if (!db) return []; await ensureDatabaseSchema();
  const rows = await db`SELECT id, email, course_slug, registered_at, ip FROM course_leads ORDER BY registered_at DESC`;
  return (rows as Record<string, unknown>[]).map((row) => ({ id: String(row.id), email: String(row.email), courseSlug: String(row.course_slug), registeredAt: new Date(String(row.registered_at)).toISOString(), ip: row.ip ? String(row.ip) : undefined }));
}
export async function getAllCourseLeads(): Promise<CourseLeadRecord[]> { return getDatabase() ? getDatabaseLeads() : ensureDataFile(); }
export async function saveCourseLead({ email, courseSlug, ip = 'Unknown' }: { email: string; courseSlug: string; ip?: string }): Promise<CourseLeadRecord> {
  const normEmail = email.trim().toLowerCase(); const record: CourseLeadRecord = { id: `lead_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`, email: normEmail, courseSlug, registeredAt: new Date().toISOString(), ip };
  const db = getDatabase();
  if (db) {
    await ensureDatabaseSchema();
    const rows = await db`INSERT INTO course_leads (id, email, course_slug, registered_at, ip) VALUES (${record.id}, ${record.email}, ${record.courseSlug}, ${record.registeredAt}, ${record.ip}) ON CONFLICT (email, course_slug) DO UPDATE SET registered_at = EXCLUDED.registered_at, ip = EXCLUDED.ip RETURNING id, email, course_slug, registered_at, ip`;
    const row = (rows as unknown as Record<string, unknown>[])[0]; record.id = String(row.id); record.registeredAt = new Date(String(row.registered_at)).toISOString(); record.ip = row.ip ? String(row.ip) : undefined;
  } else {
    const leads = ensureDataFile(); const existingIndex = leads.findIndex((lead) => lead.email === normEmail && lead.courseSlug === courseSlug); if (existingIndex >= 0) leads[existingIndex] = record; else leads.unshift(record);
    try { fs.writeFileSync(LEADS_FILE, JSON.stringify(leads, null, 2), 'utf-8'); } catch (err) { console.error('[Leads Storage] Failed to write leads file:', err); }
  }
  notifyNewLead(record).catch(() => {}); return record;
}
export async function exportLeadsToCsv(): Promise<string> { const leads = await getAllCourseLeads(); const rows = leads.map((lead) => [`"${lead.email}"`, `"${lead.courseSlug}"`, `"${lead.registeredAt}"`, `"${lead.ip || ''}"`]); return [['Email', 'Course', 'RegisteredAt', 'IP'].join(','), ...rows.map((row) => row.join(','))].join('\n'); }
async function notifyNewLead(lead: CourseLeadRecord) {
  const botToken = process.env.TELEGRAM_BOT_TOKEN; const chatId = process.env.TELEGRAM_HDQT_GROUP_ID || process.env.TELEGRAM_ADMIN_CHAT_ID; const topicId = process.env.TELEGRAM_HDQT_TOPIC_ID;
  if (botToken && chatId) { try { const text = `🎓 <b>HỌC VIÊN MỚI MỞ KHÓA KHÓA HỌC!</b>\n\n• <b>Email:</b> <code>${lead.email}</code>\n• <b>Khóa học:</b> <code>${lead.courseSlug}</code>\n• <b>Thời gian:</b> <code>${new Date().toLocaleString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh' })}</code>\n• <b>IP:</b> <code>${lead.ip}</code>`; const body: Record<string, string | number> = { chat_id: chatId, text, parse_mode: 'HTML' }; if (topicId) body.message_thread_id = parseInt(topicId, 10); await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); } catch {} }
  const resendApiKey = process.env.RESEND_API_KEY; if (resendApiKey) { try { await fetch('https://api.resend.com/contacts', { method: 'POST', headers: { Authorization: `Bearer ${resendApiKey}`, 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0 TraiCaiNghien/1.0' }, body: JSON.stringify({ email: lead.email, unsubscribed: false }) }); } catch {} }
}
