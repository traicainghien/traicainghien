import { NextRequest, NextResponse } from 'next/server';
import { verifyStoredOtp } from '@/lib/courseOtpStorage';
import { saveCourseLead } from '@/lib/courseLeadsStorage';
import { createSignedToken, readJsonBody, requireSecret, RequestBodyTooLargeError, getClientIp } from '@/lib/security';

const ALLOWED_COURSE_SLUGS = new Set(['7-ngay-tap-trung', '25-ngay-thoi-quen']);

export async function POST(request: NextRequest) {
  try {
    const body = await readJsonBody<{ email?: unknown; courseSlug?: string; otpCode?: string }>(request, 8 * 1024);
    const { email, courseSlug, otpCode } = body;

    if (typeof email !== 'string' || typeof otpCode !== 'string' || !email || !otpCode) {
      return NextResponse.json(
        { success: false, error: 'Vui lòng cung cấp đầy đủ email và mã OTP.' },
        { status: 400 }
      );
    }

    const normEmail = email.trim().toLowerCase();
    const slug = (courseSlug || '7-ngay-tap-trung').trim().toLowerCase();
    if (!ALLOWED_COURSE_SLUGS.has(slug) || !/^\d{6}$/.test(otpCode.trim())) {
      return NextResponse.json(
        { success: false, error: 'Thông tin khóa học hoặc mã OTP không hợp lệ.' },
        { status: 400 }
      );
    }

    // Verify OTP
    const verifyResult = await verifyStoredOtp(normEmail, slug, otpCode);

    if (!verifyResult.valid) {
      return NextResponse.json(
        { success: false, error: verifyResult.error || 'Mã xác thực không hợp lệ.' },
        { status: 400 }
      );
    }

    // Capture IP
    const ip = getClientIp(request);

    // Save Verified Lead
    await saveCourseLead({
      email: normEmail,
      courseSlug: slug,
      ip,
    });

    const token = createSignedToken({
      email: normEmail,
      courseSlug: slug,
      verifiedAt: Date.now(),
    }, requireSecret('COURSE_SESSION_SECRET'), 30 * 24 * 60 * 60);

    const response = NextResponse.json({
      success: true,
      user: {
        email: normEmail,
        courseSlug: slug,
      },
    });

    // Set 30-day cookie
    response.cookies.set('tcn_course_session', token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      path: '/',
      maxAge: 30 * 24 * 60 * 60, // 30 days
    });

    return response;
  } catch (err: any) {
    console.error('[OTP Verify Error]', err);
    if (err instanceof RequestBodyTooLargeError) {
      return NextResponse.json({ success: false, error: 'Dá»¯ liá»‡u gá»­i lÃªn quÃ¡ lá»›n.' }, { status: 413 });
    }
    return NextResponse.json(
      { success: false, error: 'Lỗi xác thực hệ thống. Vui lòng thử lại.' },
      { status: 500 }
    );
  }
}
