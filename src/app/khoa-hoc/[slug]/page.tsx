import React from 'react';
import { notFound } from 'next/navigation';
import { cookies } from 'next/headers';
import type { Metadata } from 'next';
import { getCourseBySlug, getAllCourses } from '@/data/courses';
import CourseView from '@/components/courses/CourseView';
import { verifySignedToken } from '@/lib/security';
import { absoluteUrl, createBreadcrumbJsonLd } from '@/lib/seo';
import { headers } from 'next/headers';

interface PageProps {
  params: Promise<{ slug: string }>;
}

export async function generateStaticParams() {
  const courses = getAllCourses();
  return courses.map((course) => ({
    slug: course.slug,
  }));
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params;
  const course = getCourseBySlug(slug);

  if (!course) {
    return {
      title: 'Khóa học không tồn tại — Trại Cai Nghiện',
    };
  }

  const title = `${course.title} — Trại Cai Nghiện`;
  const description = course.tagline;
  const url = absoluteUrl(`/khoa-hoc/${course.slug}`);

  return {
    title,
    description,
    openGraph: {
      title,
      description,
      url,
      siteName: 'Trại Cai Nghiện',
      locale: 'vi_VN',
      type: 'website',
    },
    twitter: {
      card: 'summary_large_image',
      title,
      description,
    },
    alternates: {
      canonical: url,
    },
  };
}

export default async function CourseDetailPage({ params }: PageProps) {
  const nonce = (await headers()).get('x-nonce') ?? undefined;
  const { slug } = await params;
  const course = getCourseBySlug(slug);

  if (!course) {
    notFound();
  }

  const sessionToken = (await cookies()).get('tcn_course_session')?.value;
  const session = sessionToken
    ? verifySignedToken<{ email: string; courseSlug: string }>(
        sessionToken,
        process.env.COURSE_SESSION_SECRET?.trim() || ''
      )
    : null;
  const isAuthorized = session?.courseSlug === slug && Boolean(session.email);
  const clientCourse = isAuthorized
    ? course
    : { ...course, days: [], totalDays: course.totalDays };

  const breadcrumbJsonLd = createBreadcrumbJsonLd([
    { name: 'Trang chủ', path: '/' },
    { name: 'Khóa học', path: '/khoa-hoc' },
    { name: course.title, path: `/khoa-hoc/${course.slug}` },
  ]);

  return (
    <>
      <script
        type="application/ld+json"
        nonce={nonce}
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbJsonLd) }}
      />
      <CourseView course={clientCourse} initialUserEmail={isAuthorized ? session.email : null} />
    </>
  );
}
