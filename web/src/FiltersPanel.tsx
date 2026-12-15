import { useMemo, useRef, useState } from 'react';
import type { Legal, Listing, PropertyType, SourceId } from './types';
import { LEGAL_NAMES, SOURCE_NAMES, TYPE_NAMES } from './types';
import { DEFAULT_FILTERS, type Filters } from './filters';

interface Props {
  items: Listing[];
  filters: Filters;
  setFilters: (f: Filters) => void;
  onExport: () => void;
  onImport: (file: File) => void;
}

function toggleIn<T>(list: T[], v: T): T[] {
  return list.includes(v) ? list.filter((x) => x !== v) : [...list, v];
}

export function FiltersPanel({ items, filters: f, setFilters, onExport, onImport }: Props) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [shownOnPhone, setShownOnPhone] = useState(false);
  const set = <K extends keyof Filters>(k: K, v: Filters[K]) => setFilters({ ...f, [k]: v });

  const counts = useMemo(() => {
    const open = items.filter((x) => x.status === 'open');
    const by = <K extends string>(key: (x: Listing) => K | undefined) => {
      const m = new Map<K, number>();
      for (const x of open) {
        const k = key(x);
        if (k) m.set(k, (m.get(k) ?? 0) + 1);
      }
      return m;
    };
    return {
      types: by((x) => x.type),
      districts: by((x) => x.district),
      legal: by((x) => x.legal),
      sources: by((x) => x.sources[0].source),
    };
  }, [items]);

  const districts = [...counts.districts.entries()].sort((a, b) => b[1] - a[1]);
  const num = (v: string) => (v === '' ? 0 : Math.max(0, Number(v)));

  return (
    <aside className={shownOnPhone ? 'panel phone-open' : 'panel'} aria-label="Bộ lọc">
      <div className="panel-head">
        <h2>Bộ lọc</h2>
        <div className="row-buttons">
          <button className="link" onClick={() => setFilters({ ...DEFAULT_FILTERS, sort: f.sort })}>Xóa lọc</button>
          <button className="link phone-only" aria-expanded={shownOnPhone} onClick={() => setShownOnPhone(!shownOnPhone)}>
            {shownOnPhone ? 'Ẩn bộ lọc' : 'Hiện bộ lọc'}
          </button>
        </div>
      </div>

      <div className="group">
        <label className="group-label" htmlFor="q">Tìm kiếm</label>
        <input id="q" className="input" placeholder="Tên đường, phường, từ khóa…" value={f.q}
          onChange={(e) => set('q', e.target.value)} />
      </div>

      <div className="group">
        <span className="group-label">Loại nhà đất</span>
        <div className="chips">
          {(Object.keys(TYPE_NAMES) as PropertyType[]).filter((t) => counts.types.has(t)).map((t) => (
            <button key={t} className={f.types.includes(t) ? 'chip on' : 'chip'} onClick={() => set('types', toggleIn(f.types, t))}>
              {TYPE_NAMES[t]} <span className="count">{counts.types.get(t)}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="group">
        <span className="group-label">Khu vực (quận/huyện cũ)</span>
        <div className="chips">
          {districts.map(([d, n]) => (
            <button key={d} className={f.districts.includes(d) ? 'chip square on' : 'chip square'}
              onClick={() => set('districts', toggleIn(f.districts, d))}>
              {d} <span className="count">{n}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="group">
        <span className="group-label">Giá (tỷ đồng)</span>
        <div className="range">
          <input className="input small" type="number" min={0} step={0.5} placeholder="Từ" aria-label="Giá từ (tỷ)"
            value={f.priceMin || ''} onChange={(e) => set('priceMin', num(e.target.value))} />
          <span>–</span>
          <input className="input small" type="number" min={0} step={0.5} placeholder="Đến" aria-label="Giá đến (tỷ)"
            value={f.priceMax || ''} onChange={(e) => set('priceMax', num(e.target.value))} />
        </div>
        <label className="check">
          <input type="checkbox" checked={f.hideNoPrice} onChange={(e) => set('hideNoPrice', e.target.checked)} />
          Ẩn tin "Thỏa thuận"
        </label>
      </div>

      <div className="group">
        <span className="group-label">Diện tích (m²)</span>
        <div className="range">
          <input className="input small" type="number" min={0} step={10} placeholder="Từ" aria-label="Diện tích từ"
            value={f.areaMin || ''} onChange={(e) => set('areaMin', num(e.target.value))} />
          <span>–</span>
          <input className="input small" type="number" min={0} step={10} placeholder="Đến" aria-label="Diện tích đến"
            value={f.areaMax || ''} onChange={(e) => set('areaMax', num(e.target.value))} />
        </div>
      </div>

      <div className="group">
        <span className="group-label">Pháp lý (người bán tự khai)</span>
        <div className="chips">
          {(Object.keys(LEGAL_NAMES) as Legal[]).filter((l) => counts.legal.has(l)).map((l) => (
            <button key={l} className={f.legal.includes(l) ? 'chip on' : 'chip'} onClick={() => set('legal', toggleIn(f.legal, l))}>
              {LEGAL_NAMES[l]} <span className="count">{counts.legal.get(l)}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="group">
        <label className="group-label" htmlFor="new">Mới đăng</label>
        <select id="new" className="input small" value={f.newWithin} onChange={(e) => set('newWithin', Number(e.target.value))}>
          <option value={0}>Bất kỳ lúc nào</option>
          <option value={1}>Hôm nay</option>
          <option value={3}>3 ngày qua</option>
          <option value={7}>7 ngày qua</option>
          <option value={30}>30 ngày qua</option>
        </select>
        <label className="check">
          <input type="checkbox" checked={f.dropped} onChange={(e) => set('dropped', e.target.checked)} />
          Chỉ tin đã giảm giá
        </label>
      </div>

      <div className="group">
        <span className="group-label">Nguồn</span>
        <div className="chips">
          {(Object.keys(SOURCE_NAMES) as SourceId[]).filter((s) => counts.sources.has(s)).map((s) => (
            <button key={s} className={f.sources.includes(s) ? 'chip on' : 'chip'} onClick={() => set('sources', toggleIn(f.sources, s))}>
              {SOURCE_NAMES[s]} <span className="count">{counts.sources.get(s)}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="group">
        <span className="group-label">Tin của bạn</span>
        <div className="chips">
          {([['all', 'Tất cả'], ['star', '★ Đã lưu'], ['seen', 'Đã xem']] as const).map(([k, label]) => (
            <button key={k} className={f.mark === k ? 'chip on' : 'chip'} onClick={() => set('mark', k)}>{label}</button>
          ))}
        </div>
        <label className="check">
          <input type="checkbox" checked={f.showHidden} onChange={(e) => set('showHidden', e.target.checked)} />
          Hiện tin đã ẩn
        </label>
        <label className="check">
          <input type="checkbox" checked={f.showClosed} onChange={(e) => set('showClosed', e.target.checked)} />
          Hiện tin đã gỡ
        </label>
        <div className="row-buttons">
          <button className="link" onClick={onExport}>Xuất dữ liệu đã lưu</button>
          <button className="link" onClick={() => fileRef.current?.click()}>Nhập</button>
          <input ref={fileRef} type="file" accept="application/json" hidden
            onChange={(e) => e.target.files?.[0] && onImport(e.target.files[0])} />
        </div>
      </div>
    </aside>
  );
}
