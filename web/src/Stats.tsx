import type { Listing, Meta, PropertyType } from './types';
import { TYPE_NAMES } from './types';
import { formatPerM2, formatPrice } from './format';

function median(v: number[]): number | undefined {
  if (!v.length) return undefined;
  const s = [...v].sort((a, b) => a - b);
  const mid = s.length >> 1;
  return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}

/** Numbers for the listings that match the current filters. */
export function Stats({ items, meta }: { items: Listing[]; meta: Meta }) {
  const open = items.filter((x) => x.status === 'open');

  const byDistrict = new Map<string, Listing[]>();
  for (const x of open) {
    if (!x.district) continue;
    byDistrict.set(x.district, [...(byDistrict.get(x.district) ?? []), x]);
  }
  const districtRows = [...byDistrict.entries()]
    .map(([d, xs]) => ({
      d,
      n: xs.length,
      perM2: median(xs.filter((x) => x.type === 'nha' || x.type === 'dat').map((x) => x.pricePerM2!).filter(Boolean)),
      price: median(xs.map((x) => x.price!).filter(Boolean)),
    }))
    .filter((r) => r.n >= 5) // a district with 1–4 listings gives a meaningless median
    .sort((a, b) => (b.perM2 ?? 0) - (a.perM2 ?? 0));
  const maxPerM2 = Math.max(1, ...districtRows.map((r) => r.perM2 ?? 0));

  const byType = new Map<PropertyType, number>();
  for (const x of open) byType.set(x.type, (byType.get(x.type) ?? 0) + 1);
  const typeRows = [...byType.entries()].sort((a, b) => b[1] - a[1]);
  const maxType = Math.max(1, ...typeRows.map((r) => r[1]));

  const hist = meta.history.slice(-60);
  const maxOpen = Math.max(1, ...hist.map((h) => h.open));
  const W = 600, H = 140;
  const pts = hist.map((h, i) => `${(i / Math.max(1, hist.length - 1)) * W},${H - (h.open / maxOpen) * (H - 10)}`).join(' ');

  return (
    <div className="stats-grid">
      <div className="card wide">
        <h2>Giá/m² trung vị theo khu vực</h2>
        <p className="note">Chỉ tính nhà và đất có giá và diện tích, khu vực có từ 5 tin. Theo bộ lọc hiện tại.</p>
        <div className="bars">
          {districtRows.map((r) => (
            <div className="bar-row" key={r.d}>
              <span className="bar-label">{r.d}</span>
              <span className="bar-track"><span className="bar" style={{ width: `${((r.perM2 ?? 0) / maxPerM2) * 100}%` }} /></span>
              <span className="bar-n">{formatPerM2(r.perM2)}</span>
              <span className="bar-extra">{r.n} tin · giá giữa {formatPrice(r.price)}</span>
            </div>
          ))}
          {!districtRows.length && <div className="empty">Chưa có dữ liệu.</div>}
        </div>
      </div>
      <div className="card">
        <h2>Theo loại</h2>
        <p className="note">Số tin đang rao.</p>
        <div className="bars">
          {typeRows.map(([t, n]) => (
            <div className="bar-row" key={t}>
              <span className="bar-label">{TYPE_NAMES[t]}</span>
              <span className="bar-track"><span className="bar alt" style={{ width: `${(n / maxType) * 100}%` }} /></span>
              <span className="bar-n">{n}</span>
            </div>
          ))}
        </div>
      </div>
      <div className="card">
        <h2>Số tin đang rao theo ngày</h2>
        <p className="note">Toàn bộ nguồn, {hist.length} ngày gần nhất.</p>
        {hist.length > 1 ? (
          <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Số tin đang rao theo ngày">
            <polyline points={pts} fill="none" stroke="var(--accent)" strokeWidth="2.5" />
          </svg>
        ) : <div className="empty">Cần ít nhất 2 ngày dữ liệu.</div>}
      </div>
    </div>
  );
}
