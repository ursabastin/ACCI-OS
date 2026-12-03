import { useEffect, useMemo, useState } from 'react';
import { BookOpen, FileText, FlaskConical, HelpCircle, Search, X } from 'lucide-react';
import type { AppDatabaseSnapshot } from '@bca/core';

interface Props {
  open: boolean;
  db: AppDatabaseSnapshot;
  onClose: () => void;
  onJump: (tab: string) => void;
}

export function CommandPalette({ open, db, onClose, onJump }: Props) {
  const [query, setQuery] = useState('');

  useEffect(() => {
    if (!open) setQuery('');
  }, [open]);

  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    const items: Array<{
      id: string;
      kind: 'Topic' | 'Lab' | 'Note' | 'MCQ';
      title: string;
      meta: string;
      tab: string;
    }> = [];
    const subMap = new Map(db.subjects.map((s) => [s.id, s.shortName]));

    for (const t of db.topics) {
      if (!q || t.verbatimText.toLowerCase().includes(q) || t.topicCode.toLowerCase().includes(q)) {
        items.push({
          id: t.id,
          kind: 'Topic',
          title: `${t.topicCode} — ${t.verbatimText}`,
          meta: subMap.get(t.subjectId) ?? 'Syllabus',
          tab: 'syllabus',
        });
      }
      if (items.length >= 6 && !q) break;
    }
    for (const l of db.labAssignments) {
      if (!q || l.title.toLowerCase().includes(q)) {
        items.push({
          id: l.id,
          kind: 'Lab',
          title: `Lab #${l.assignmentNo}: ${l.title}`,
          meta: `${subMap.get(l.subjectId) ?? ''} • ${l.workbookRef}`,
          tab: 'labs',
        });
      }
    }
    for (const n of db.notes) {
      if (!q || n.title.toLowerCase().includes(q) || n.markdownBody.toLowerCase().includes(q)) {
        items.push({
          id: n.id,
          kind: 'Note',
          title: n.title,
          meta: subMap.get(n.subjectId) ?? 'Notes',
          tab: 'notes',
        });
      }
    }
    if (q) {
      for (const m of db.mcqQuestions) {
        if (m.questionText.toLowerCase().includes(q)) {
          items.push({
            id: m.id,
            kind: 'MCQ',
            title: m.questionText,
            meta: `${subMap.get(m.subjectId ?? '') ?? 'BCA'} • 4-Option Question`,
            tab: 'cet',
          });
        }
      }
    }
    return items.slice(0, 14);
  }, [db, query]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-[#1C1917]/35 px-4 pt-24 backdrop-blur-[2px]"
      onClick={onClose}
    >
      <div
        className="w-full max-w-2xl overflow-hidden rounded-2xl border border-[#E6E1D6] bg-white shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-3 border-b border-[#E6E1D6] px-4 py-3.5">
          <Search className="h-4 w-4 text-[#78716C]" />
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search syllabus topics, lab workbooks, 8-subject notes, or 4-option questions..."
            className="flex-1 bg-transparent text-sm text-[#1C1917] placeholder-[#8A8279] focus:outline-none"
          />
          <button
            onClick={onClose}
            className="rounded-md p-1 text-[#78716C] hover:bg-[#F3F0E8] hover:text-[#1C1917]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="max-h-96 overflow-y-auto p-2">
          {results.length === 0 ? (
            <div className="py-10 text-center text-sm text-[#78716C]">
              No matching Semester 1 records found.
            </div>
          ) : (
            results.map((item) => {
              const Icon =
                item.kind === 'Topic'
                  ? BookOpen
                  : item.kind === 'Lab'
                    ? FlaskConical
                    : item.kind === 'Note'
                      ? FileText
                      : HelpCircle;
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    onJump(item.tab);
                    onClose();
                  }}
                  className="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left transition hover:bg-[#F6F4EF]"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-[#F3F0E8] text-[#57534E]">
                      <Icon className="h-3.5 w-3.5" />
                    </div>
                    <div className="min-w-0">
                      <div className="truncate text-sm font-medium text-[#1C1917]">{item.title}</div>
                      <div className="truncate text-xs text-[#78716C]">{item.meta}</div>
                    </div>
                  </div>
                  <span className="shrink-0 rounded border border-[#E6E1D6] bg-[#FAF8F4] px-2 py-0.5 text-[10px] font-semibold uppercase text-[#57534E]">
                    {item.kind}
                  </span>
                </button>
              );
            })
          )}
        </div>

        <div className="flex items-center justify-between border-t border-[#EFECE4] bg-[#FAF8F4] px-4 py-2 text-[11px] text-[#78716C]">
          <span>100% Offline Local Search</span>
          <span>ESC to close</span>
        </div>
      </div>
    </div>
  );
}
