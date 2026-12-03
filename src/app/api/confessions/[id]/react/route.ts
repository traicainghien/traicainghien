import { NextRequest, NextResponse } from 'next/server';
import { addReaction } from '@/lib/confessionsStorage';
import { getClientIp, readJsonBody, RequestBodyTooLargeError } from '@/lib/security';
import { ReactionType } from '@/types/confession';

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params;
    const body = await readJsonBody<{ reactionType?: ReactionType }>(request, 4 * 1024);
    const reactionType = body.reactionType;

    const allowedReactionTypes: ReactionType[] = ['feel_you', 'hug', 'not_alone'];
    if (typeof reactionType !== 'string' || !allowedReactionTypes.includes(reactionType as ReactionType)) {
      return NextResponse.json(
        { success: false, message: 'Loại cảm xúc không hợp lệ.' },
        { status: 400 }
      );
    }

    const ip = getClientIp(request);

    const result = await addReaction(id, reactionType as ReactionType, ip);

    if (!result.success) {
      return NextResponse.json(
        { success: false, message: result.message || 'Không thể cập nhật cảm xúc.' },
        { status: 404 }
      );
    }

    return NextResponse.json({
      success: true,
      counts: result.counts,
      message: result.message,
    });
  } catch (error) {
    console.error('Error adding reaction:', error);
    if (error instanceof RequestBodyTooLargeError) {
      return NextResponse.json({ success: false, message: 'Dá»¯ liá»‡u gá»­i lÃªn quÃ¡ lá»›n.' }, { status: 413 });
    }
    return NextResponse.json(
      { success: false, message: 'Lỗi cập nhật phản hồi.' },
      { status: 500 }
    );
  }
}
