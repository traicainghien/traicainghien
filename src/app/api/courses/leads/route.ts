import { NextRequest, NextResponse } from 'next/server';
import { getAllCourseLeads, exportLeadsToCsv } from '@/lib/courseLeadsStorage';
import { isAuthorizedRequest, requireSecret } from '@/lib/security';

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const format = searchParams.get('format');
  if (!isAuthorizedRequest(request, requireSecret('MODERATION_SECRET'))) {
    return NextResponse.json(
      { error: 'Unauthorized: Secret key is invalid' },
      { status: 401 }
    );
  }

  if (format === 'csv') {
    const csvContent = await exportLeadsToCsv();
    return new NextResponse(csvContent, {
      status: 200,
      headers: {
        'Content-Type': 'text/csv; charset=utf-8',
        'Content-Disposition': `attachment; filename="traicainghien_course_leads_${Date.now()}.csv"`,
      },
    });
  }

  const leads = await getAllCourseLeads();
  return NextResponse.json({
    total: leads.length,
    leads,
  });
}
