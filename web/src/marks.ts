import { useCallback, useEffect, useState } from 'react';

/** Personal state per listing id, kept in this browser only. */
export type Mark = 'star' | 'seen' | 'hidden';
export type Marks = Record<string, Mark>;

const KEY = 'danang-property:marks:v1';

function load(): Marks {
  try {
    const parsed = JSON.parse(localStorage.getItem(KEY) ?? '{}');
    return parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    return {};
  }
}

export function useMarks() {
  const [marks, setMarks] = useState<Marks>(load);

  useEffect(() => {
    localStorage.setItem(KEY, JSON.stringify(marks));
  }, [marks]);

  /** Clicking the active mark again clears it. */
  const toggle = useCallback((id: string, mark: Mark) => {
    setMarks((prev) => {
      const next = { ...prev };
      if (next[id] === mark) delete next[id];
      else next[id] = mark;
      return next;
    });
  }, []);

  const exportMarks = useCallback(() => {
    const blob = new Blob([JSON.stringify(marks, null, 1)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'danang-property-marks.json';
    a.click();
    URL.revokeObjectURL(a.href);
  }, [marks]);

  const importMarks = useCallback(async (file: File) => {
    const data = JSON.parse(await file.text());
    const clean: Marks = {};
    for (const [id, m] of Object.entries(data)) {
      if (m === 'star' || m === 'seen' || m === 'hidden') clean[id] = m;
    }
    setMarks((prev) => ({ ...prev, ...clean }));
  }, []);

  return { marks, toggle, exportMarks, importMarks };
}
