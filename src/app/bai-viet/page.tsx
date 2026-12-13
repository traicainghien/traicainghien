"use client";

import React, { useState, useEffect, Suspense } from "react";
import Link from "next/link";
import Image from "next/image";
import { useSearchParams } from "next/navigation";
import { articles } from "@/data/articles";
import { focusReadingPath } from "@/data/focusReadingPath";
import { ArrowRight, ArrowLeft, Clock } from "lucide-react";

const ITEMS_PER_PAGE = 15;

function BaiVietContent() {
  const searchParams = useSearchParams();
  const [activeTab, setActiveTab] = useState<string>("ALL");
  const [currentPage, setCurrentPage] = useState<number>(1);

  // Sync activeTab with URL search params (?chude=... or ?tab=...)
  useEffect(() => {
    const tabParam = searchParams.get("chude") || searchParams.get("tab");
    if (tabParam) {
      setActiveTab(tabParam);
      setCurrentPage(1);
    } else {
      setActiveTab("ALL");
    }
  }, [searchParams]);

  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    setCurrentPage(1);
    if (typeof window !== "undefined") {
      const url = tab === "ALL" ? "/bai-viet" : `/bai-viet?chude=${tab}`;
      window.history.pushState(null, "", url);
    }
  };

  const articleMatchesTab = (article: (typeof articles)[0], tab: string) => {
    if (tab === "ALL") return true;
    // Riêng mục Sách Hay: Chỉ để các bài viết nói về 1 cuốn sách cụ thể
    if (tab === "SachHay") {
      return article.pillarTag === "SachHay" || article.slug.startsWith("review-sach-");
    }
    if (article.pillarTag === tab) return true;
    if (article.categories && article.categories.includes(tab as any)) return true;
    if (article.tags && (article.tags.includes(`#${tab}`) || article.tags.includes(tab))) return true;
    return false;
  };

  const filteredArticles = activeTab === "ALL" 
    ? articles 
    : articles.filter((a) => articleMatchesTab(a, activeTab));

  const getCount = (tag: string) => {
    if (tag === "ALL") return articles.length;
    return articles.filter((a) => articleMatchesTab(a, tag)).length;
  };

  const totalPages = Math.ceil(filteredArticles.length / ITEMS_PER_PAGE);
  const currentArticles = filteredArticles.slice(
    (currentPage - 1) * ITEMS_PER_PAGE,
    currentPage * ITEMS_PER_PAGE
  );

  const getTagColor = (tag: string) => {
    switch (tag) {
      case "HieuHanhVi":
        return "bg-[#EBF0EC] text-[#3A5A40]";
      case "XayDungThoiQuen":
        return "bg-[#F9EFE9] text-[#C27D53]";
      case "LayLaiSuTapTrung":
        return "bg-blue-50 text-blue-800";
      case "TrietHocCuocSong":
        return "bg-stone-100 text-stone-800";
      case "QuanTriCamXuc":
        return "bg-rose-50 text-rose-800";
      case "HieuUngTamLy":
        return "bg-purple-50 text-purple-800";
      case "SachHay":
        return "bg-amber-50 text-amber-800";
      case "RenLuyenBoNao":
        return "bg-emerald-50 text-emerald-800";
      default:
        return "bg-[#FAF7F2] text-[#6B726E]";
    }
  };

  return (
    <div className="max-w-[1400px] w-full mx-auto px-4 sm:px-6 lg:px-10 py-16 space-y-12 animate-fadeIn">
      
      {/* Header */}
      <div className="text-center space-y-4 max-w-3xl mx-auto">
        <span className="text-xs font-bold uppercase tracking-wider text-[#3A5A40] dark:text-[#78A380] bg-[#EBF0EC] dark:bg-[#202A23] px-4 py-1.5 rounded-full inline-block">
          Kho Tàng Tri Thức • Trại Cai Nghiện
        </span>
        <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold font-serif text-[#2D312E] dark:text-[#F0ECE6] tracking-tight">
          Lấy Lại Sự Tập Trung & Làm Chủ Hành Vi
        </h1>
        <p className="text-sm md:text-base text-[#6B726E] dark:text-[#9DA39F] leading-relaxed">
          Đúc kết khoa học thần kinh, phương pháp Deep Work và kỷ luật không gồng để bạn giải phóng khỏi xao nhãng số, lấy lại sự tập trung và sống có chủ đích.
        </p>
      </div>

      {/* 8 Chủ Đề Filter - Tinh gọn, thẩm mỹ Zen Minimalist (Ưu tiên #LayLaiSuTapTrung) */}
      <div className="flex flex-wrap items-center justify-center gap-2 sm:gap-2.5 max-w-5xl mx-auto">
        <button
          onClick={() => handleTabChange("ALL")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm ${
            activeTab === "ALL"
              ? "bg-[#3A5A40] text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-[#3A5A40]"
          }`}
        >
          Tất Cả ({getCount("ALL")})
        </button>

        <button
          onClick={() => handleTabChange("LayLaiSuTapTrung")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "LayLaiSuTapTrung"
              ? "bg-blue-700 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-blue-600"
          }`}
        >
          <span>🎯</span>
          <span>#LayLaiSuTapTrung</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "LayLaiSuTapTrung" ? "bg-white/20 text-white" : "bg-blue-50 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300"
          }`}>
            {getCount("LayLaiSuTapTrung")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("HieuHanhVi")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "HieuHanhVi"
              ? "bg-[#3A5A40] text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-[#3A5A40]"
          }`}
        >
          <span>🌱</span>
          <span>#HieuHanhVi</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "HieuHanhVi" ? "bg-white/20 text-white" : "bg-[#EBF0EC] dark:bg-[#202A23] text-[#3A5A40] dark:text-[#78A380]"
          }`}>
            {getCount("HieuHanhVi")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("XayDungThoiQuen")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "XayDungThoiQuen"
              ? "bg-[#C27D53] text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-[#C27D53]"
          }`}
        >
          <span>🛠️</span>
          <span>#XayDungThoiQuen</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "XayDungThoiQuen" ? "bg-white/20 text-white" : "bg-[#F9EFE9] dark:bg-[#2D231C] text-[#C27D53] dark:text-[#D48C62]"
          }`}>
            {getCount("XayDungThoiQuen")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("TrietHocCuocSong")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "TrietHocCuocSong"
              ? "bg-stone-700 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-stone-600"
          }`}
        >
          <span>📜</span>
          <span>#TrietHocCuocSong</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "TrietHocCuocSong" ? "bg-white/20 text-white" : "bg-stone-100 dark:bg-stone-800 text-stone-800 dark:text-stone-300"
          }`}>
            {getCount("TrietHocCuocSong")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("QuanTriCamXuc")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "QuanTriCamXuc"
              ? "bg-rose-700 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-rose-600"
          }`}
        >
          <span>🌊</span>
          <span>#QuanTriCamXuc</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "QuanTriCamXuc" ? "bg-white/20 text-white" : "bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300"
          }`}>
            {getCount("QuanTriCamXuc")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("HieuUngTamLy")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "HieuUngTamLy"
              ? "bg-purple-800 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-purple-700"
          }`}
        >
          <span>🧠</span>
          <span>#HieuUngTamLy</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "HieuUngTamLy" ? "bg-white/20 text-white" : "bg-purple-50 dark:bg-purple-950/60 text-purple-800 dark:text-purple-300"
          }`}>
            {getCount("HieuUngTamLy")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("SachHay")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "SachHay"
              ? "bg-amber-700 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-amber-600"
          }`}
        >
          <span>📚</span>
          <span>#SachHay</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "SachHay" ? "bg-white/20 text-white" : "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300"
          }`}>
            {getCount("SachHay")}
          </span>
        </button>

        <button
          onClick={() => handleTabChange("RenLuyenBoNao")}
          className={`px-4 py-2.5 rounded-2xl text-xs md:text-sm font-semibold transition-all shadow-sm flex items-center gap-1.5 ${
            activeTab === "RenLuyenBoNao"
              ? "bg-emerald-700 text-white shadow-md scale-105"
              : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] hover:border-emerald-600"
          }`}
        >
          <span>⚡</span>
          <span>#RenLuyenBoNao</span>
          <span className={`text-[11px] px-1.5 py-0.5 rounded-full font-bold ${
            activeTab === "RenLuyenBoNao" ? "bg-white/20 text-white" : "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300"
          }`}>
            {getCount("RenLuyenBoNao")}
          </span>
        </button>
      </div>

      <section aria-labelledby="focus-path-title" className="rounded-3xl border border-[#DDE5DC] dark:border-[#35463A] bg-[#F2F5EE] dark:bg-[#1E2921] p-6 sm:p-8">
        <div className="max-w-3xl mb-6">
          <h2 id="focus-path-title" className="font-serif text-2xl font-bold text-[#2D312E] dark:text-[#F0ECE6]">Bắt đầu lấy lại sự tập trung từ đâu?</h2>
          <p className="mt-2 text-sm leading-relaxed text-[#526157] dark:text-[#B8C6BA]">Đọc theo 5 bước, từ nhận ra lúc mình xao nhãng đến xây một thói quen nhỏ có thể duy trì. Mỗi bài đều có một việc để thử ngay.</p>
        </div>
        <ol className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {focusReadingPath.map((item, index) => {
            const article = articles.find(candidate => candidate.slug === item.slug);
            if (!article) return null;
            return (
              <li key={item.slug} className="rounded-2xl bg-white dark:bg-[#26352A] p-5 border border-[#E2E9DF] dark:border-[#3B4E3F]">
                <span className="text-xs font-semibold text-[#3A5A40] dark:text-[#9ED3A6]">Bước {index + 1} · {item.step}</span>
                <h3 className="mt-2 font-semibold text-[#2D312E] dark:text-[#F0ECE6] leading-snug">
                  <Link href={`/bai-viet/${item.slug}`} className="hover:underline">{article.title}</Link>
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-[#526157] dark:text-[#B8C6BA]">{item.summary}</p>
              </li>
            );
          })}
        </ol>
      </section>

      {/* Articles Grid (To hơn 25%, mở rộng sang 2 bên) */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 md:gap-10">
        {currentArticles.map((article) => (
          <article
            key={article.slug}
            className="group zen-card overflow-hidden flex flex-col hover:shadow-xl transition-all duration-300 border border-[#E6E1D8] dark:border-[#2E3531] bg-white dark:bg-[#1D221F] rounded-3xl"
          >
            {/* Thumbnail Box - Tràn viền hoàn toàn không còn viền trắng bao quanh */}
            <Link
              href={`/bai-viet/${article.slug}`}
              className="relative h-52 sm:h-56 md:h-52 lg:h-56 w-full overflow-hidden bg-[#FAF7F2] dark:bg-[#151816] block"
            >
              <Image
                src={article.thumbnail}
                alt={article.title}
                fill
                sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
                className="object-cover transition-transform duration-700 group-hover:scale-105"
              />
              <span
                className={`absolute top-3.5 left-3.5 px-3 py-1 rounded-full text-xs font-bold backdrop-blur-md shadow-sm ${getTagColor(
                  article.pillarTag
                )}`}
              >
                #{article.pillarTag}
              </span>
              <span className="absolute top-3.5 right-3.5 px-3 py-1 rounded-full text-xs font-medium backdrop-blur-md bg-black/60 text-white shadow-sm flex items-center gap-1">
                <Clock className="w-3.5 h-3.5" /> {article.readTime}
              </span>
            </Link>

            {/* Nội dung bên dưới bài viết có padding đệm êm ái */}
            <div className="p-6 sm:p-7 flex-1 flex flex-col">
              {/* Date & Metadata Row (Phong cách tinh tế theo ảnh mẫu) */}
              <div className="text-[11px] font-semibold tracking-wider text-[#6B726E] dark:text-[#9DA39F] uppercase mb-2 flex items-center gap-1.5">
                <span>{article.date}</span>
                <span>•</span>
                <span className="text-[#3A5A40] dark:text-[#78A380] font-bold">#{article.pillarTag}</span>
              </div>

              {/* Title (Khoảng cách dòng thoáng đãng, vừa khít 2 dòng không díu chữ) */}
              <h2 className="text-lg sm:text-xl font-bold font-serif text-[#2D312E] dark:text-[#F0ECE6] mb-3 leading-[1.42] sm:leading-[1.46] tracking-normal line-clamp-2 group-hover:text-[#3A5A40] dark:group-hover:text-[#6B9A73] transition-colors">
                <Link href={`/bai-viet/${article.slug}`}>
                  {article.title}
                </Link>
              </h2>

              {/* Excerpt */}
              <p className="text-xs sm:text-sm text-[#6B726E] dark:text-[#9DA39F] leading-relaxed mb-6 flex-1 line-clamp-3">
                “{article.excerpt}”
              </p>

              {/* Footer Row */}
              <div className="pt-4 border-t border-[#E6E1D8] dark:border-[#2E3531] flex items-center justify-between text-xs sm:text-sm font-semibold text-[#3A5A40] dark:text-[#78A380]">
                <Link href={`/bai-viet/${article.slug}`} className="flex items-center gap-1.5 hover:underline font-bold">
                  <span>Đọc tiếp</span>
                  <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1.5" />
                </Link>
                <span className="text-[#6B726E] dark:text-[#9DA39F] font-normal flex items-center gap-1 text-xs">
                  <Clock className="w-3.5 h-3.5" /> {article.readTime}
                </span>
              </div>
            </div>
          </article>
        ))}
      </div>

      {/* Pagination (Hiển thị tối đa 15 box / 1 trang) */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-8">
          <button
            onClick={() => setCurrentPage((prev) => Math.max(1, prev - 1))}
            disabled={currentPage === 1}
            className="px-4 py-2 rounded-xl text-xs font-semibold border border-[#E6E1D8] dark:border-[#2E3531] bg-white dark:bg-[#1E2220] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] disabled:opacity-30 disabled:hover:text-[#6B726E] flex items-center gap-1 transition-all"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Trang trước
          </button>

          {Array.from({ length: totalPages }).map((_, idx) => (
            <button
              key={idx}
              onClick={() => setCurrentPage(idx + 1)}
              className={`w-9 h-9 rounded-xl text-xs font-bold transition-all ${
                currentPage === idx + 1
                  ? "bg-[#3A5A40] text-white shadow-sm"
                  : "bg-white dark:bg-[#1E2220] border border-[#E6E1D8] dark:border-[#2E3531] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6]"
              }`}
            >
              {idx + 1}
            </button>
          ))}

          <button
            onClick={() => setCurrentPage((prev) => Math.min(totalPages, prev + 1))}
            disabled={currentPage === totalPages}
            className="px-4 py-2 rounded-xl text-xs font-semibold border border-[#E6E1D8] dark:border-[#2E3531] bg-white dark:bg-[#1E2220] text-[#6B726E] dark:text-[#9DA39F] hover:text-[#2D312E] dark:hover:text-[#F0ECE6] disabled:opacity-30 disabled:hover:text-[#6B726E] flex items-center gap-1 transition-all"
          >
            Trang sau <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

    </div>
  );
}

export default function BaiVietPage() {
  return (
    <Suspense fallback={
      <div className="max-w-[1400px] w-full mx-auto px-4 py-24 text-center text-[#6B726E] dark:text-[#9DA39F]">
        <div className="w-8 h-8 border-2 border-[#3A5A40] border-t-transparent rounded-full animate-spin mx-auto mb-4" />
        <p className="text-sm">Đang tải kho bài viết...</p>
      </div>
    }>
      <BaiVietContent />
    </Suspense>
  );
}
