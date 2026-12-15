import { useState } from 'react';
import type { Listing } from './types';
import { LEGAL_NAMES, PLANNING_URL, SOURCE_NAMES, TYPE_NAMES } from './types';
import type { Filters, SortKey } from './filters';
import { priceDrop } from './filters';
import type { Mark, Marks } from './marks';
import { daysSince, formatArea, formatDay, formatPerM2, formatPrice, mapsUrl } from './format';

interface Props {
  items: Listing[];
  marks: Marks;
  toggle: (id: string, m: Mark) => void;
  today: Date;
  filters: Filters;
  setFilters: (f: Filters) => void;
  firstRun: boolean;
}

const PAGE = 50;
const SORT_NAMES: Record<SortKey, string> = {
  newest: 'Mới nhất', price_asc: 'Giá thấp → cao', price_desc: 'Giá cao → thấp',
  perm2_asc: 'Giá/m² thấp nhất', area_desc: 'Diện tích lớn nhất', drop: 'Giảm giá nhiều nhất',
};

export function ListingsTable({ items, marks, toggle, today, filters, setFilters, firstRun }: Props) {
  const [shown, setShown] = useState(PAGE);
  const [open, setOpen] = useState<string | null>(null);

  return (
    <>
      <div className="content-head">
        <h2>{items.length.toLocaleString('vi-VN')} tin đang rao</h2>
        <label className="sort">
          Sắp xếp{' '}
          <select value={filters.sort} onChange={(e) => setFilters({ ...filters, sort: e.target.value as SortKey })}>
            {(Object.keys(SORT_NAMES) as SortKey[]).map((k) => <option key={k} value={k}>{SORT_NAMES[k]}</option>)}
          </select>
        </label>
      </div>
      <div className="table-box">
        <table className="t">
          <thead>
            <tr>
              <th scope="col">Tin rao</th>
              <th scope="col" className="num">Giá</th>
              <th scope="col" className="num">Diện tích</th>
              <th scope="col">Pháp lý</th>
              <th scope="col">Đăng</th>
              <th scope="col"><span className="sr">Lưu / ẩn</span></th>
            </tr>
          </thead>
          <tbody>
            {items.slice(0, shown).map((x) => {
              const m = marks[x.id];
              const isNew = !firstRun && daysSince(x.firstSeen, today) < 1;
              const drop = priceDrop(x);
              const where = [x.street, x.ward, x.district].filter(Boolean).join(', ');
              const expanded = open === x.id;
              return (
                <tr key={x.id} className={x.status !== 'open' || m === 'hidden' ? 'dim' : undefined}>
                  <th scope="row">
                    <div className="title-line">
                      <span className={`type type-${x.type}`}>{TYPE_NAMES[x.type]}</span>
                      <a href={x.sources[0].url} target="_blank" rel="noopener noreferrer"
                        onClick={() => m !== 'star' && m !== 'hidden' && toggle(x.id, 'seen')}>{x.title}</a>
                      {isNew && <span className="badge">MỚI</span>}
                      {x.status !== 'open' && <span className="badge closed">ĐÃ GỠ</span>}
                    </div>
                    <div className="sub-line">{where || 'Đà Nẵng'}</div>
                    <div className="facts">
                      {x.bedrooms ? <span>{x.bedrooms} PN</span> : null}
                      {x.frontage ? <span>Ngang {x.frontage} m</span> : null}
                      {x.direction ? <span>Hướng {x.direction}</span> : null}
                      <button className="link inline" onClick={() => setOpen(expanded ? null : x.id)} aria-expanded={expanded}>
                        {expanded ? 'Thu gọn' : 'Liên hệ & kiểm tra'}
                      </button>
                    </div>
                    {expanded && (
                      <div className="check-box">
                        <p><b>Liên hệ người bán:</b> mở tin gốc để xem số điện thoại.{' '}
                          {x.sources.map((s, i) => (
                            <span key={s.url}>{i > 0 && ' · '}<a href={s.url} target="_blank" rel="noopener noreferrer">{SOURCE_NAMES[s.source]} ↗</a></span>
                          ))}
                        </p>
                        <p><b>Quy hoạch:</b> tra theo vị trí trên{' '}
                          <a href={PLANNING_URL} target="_blank" rel="noopener noreferrer">cổng GIS quy hoạch Đà Nẵng ↗</a>{' '}
                          hoặc app TTQH Đà Nẵng.{' '}
                          <a href={mapsUrl(x.lat, x.lng, `${where}, Đà Nẵng`)} target="_blank" rel="noopener noreferrer">Xem vị trí trên bản đồ ↗</a>
                        </p>
                        <p><b>Tranh chấp:</b> không có nguồn công khai. Xin trích lục / kiểm tra tại Văn phòng đăng ký đất đai trước khi đặt cọc.</p>
                        {x.priceHistory.length > 1 && (
                          <p><b>Lịch sử giá:</b> {x.priceHistory.map(([d, p]) => `${formatDay(d)}: ${formatPrice(p)}`).join(' → ')}</p>
                        )}
                      </div>
                    )}
                  </th>
                  <td className="num">
                    <div className="strong">{formatPrice(x.price)}</div>
                    <div className="small muted">{formatPerM2(x.pricePerM2)}</div>
                    {drop > 0 && <div className="drop">↓ {(drop * 100).toFixed(0)}%</div>}
                  </td>
                  <td className="num">{formatArea(x.area)}</td>
                  <td><span className={`legal legal-${x.legal}`}>{LEGAL_NAMES[x.legal]}</span></td>
                  <td className="small muted">{formatDay(x.postedAt ?? x.firstSeen)}</td>
                  <td>
                    <div className="track">
                      <button className={m === 'star' ? 'icon on' : 'icon'} aria-label="Lưu tin" aria-pressed={m === 'star'}
                        title="Lưu tin" onClick={() => toggle(x.id, 'star')}>{m === 'star' ? '★' : '☆'}</button>
                      <button className={m === 'hidden' ? 'icon on' : 'icon'} aria-label="Ẩn tin" aria-pressed={m === 'hidden'}
                        title="Ẩn tin này" onClick={() => toggle(x.id, 'hidden')}>✕</button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {items.length === 0 && <div className="empty">Không có tin nào khớp bộ lọc.</div>}
      </div>
      {shown < items.length && (
        <div className="more">
          <button className="chip" onClick={() => setShown(shown + PAGE)}>Xem thêm {Math.min(PAGE, items.length - shown)} tin</button>
        </div>
      )}
    </>
  );
}
