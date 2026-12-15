import { useEffect, useMemo, useState } from 'react';
import type { Listing, Meta } from './types';
import { SOURCE_NAMES } from './types';
import { applyFilters, filtersFromQuery, filtersToQuery, type Filters } from './filters';
import { useMarks } from './marks';
import { daysSince } from './format';
import { FiltersPanel } from './FiltersPanel';
import { ListingsTable } from './ListingsTable';
import { Stats } from './Stats';

type Tab = 'list' | 'stats' | 'guide';

interface Data {
  items: Listing[];
  meta: Meta;
}

async function loadData(): Promise<Data> {
  const get = async <T,>(name: string): Promise<T> => {
    const res = await fetch(`./data/${name}`, { cache: 'no-cache' });
    if (!res.ok) throw new Error(`${name}: HTTP ${res.status}`);
    return res.json();
  };
  const [items, meta] = await Promise.all([get<Listing[]>('listings.json'), get<Meta>('meta.json')]);
  return { items, meta };
}

function tabFromHash(): Tab {
  const h = window.location.hash.slice(1);
  return h === 'stats' || h === 'guide' ? h : 'list';
}

const TAB_NAMES: Record<Tab, string> = { list: 'Tin rao', stats: 'Thống kê', guide: 'Lưu ý khi mua' };

export function App() {
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<Filters>(() => filtersFromQuery(window.location.search));
  const [tab, setTab] = useState<Tab>(tabFromHash);
  const { marks, toggle, exportMarks, importMarks } = useMarks();
  const today = useMemo(() => new Date(), []);

  useEffect(() => {
    loadData().then(setData, (e: Error) => setError(e.message));
  }, []);

  useEffect(() => {
    const url = `${window.location.pathname}${filtersToQuery(filters)}${tab === 'list' ? '' : `#${tab}`}`;
    window.history.replaceState(null, '', url);
  }, [filters, tab]);

  const filtered = useMemo(
    () => (data ? applyFilters(data.items, filters, marks, today) : []),
    [data, filters, marks, today],
  );

  if (error) return <div className="state">Không tải được dữ liệu: {error}</div>;
  if (!data) return <div className="state">Đang tải tin rao…</div>;

  const open = data.items.filter((x) => x.status === 'open');
  // On the very first crawl every listing is "new"; only count from the second day on.
  const firstRun = data.meta.history.length <= 1;
  const newToday = firstRun ? 0 : open.filter((x) => daysSince(x.firstSeen, today) < 1).length;
  const stale = data.meta.sources.filter((s) => !s.ok);

  return (
    <div className="app">
      <header className="top">
        <div className="top-inner">
          <div className="brand">
            <div className="logo" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2">
                <path d="M3 11l9-7 9 7" /><path d="M5 10v10h14V10" /><path d="M10 20v-6h4v6" />
              </svg>
            </div>
            <div>
              <h1>Nhà đất Đà Nẵng</h1>
              <div className="sub">
                {data.meta.updatedAt ? `Cập nhật ${formatUpdated(data.meta.updatedAt)}` : 'Đang chờ lần thu thập đầu tiên'} · tự động mỗi ngày lúc 06:00
              </div>
            </div>
          </div>
          <div className="stats">
            <Stat value={open.length} label="tin đang rao" />
            <Stat value={newToday} label="tin mới hôm nay" accent />
            <Stat value={data.meta.sources.filter((s) => s.ok).length} label="nguồn hoạt động" />
          </div>
        </div>
      </header>

      <div className="container">
        <div className="notice" role="note">
          Dữ liệu lấy từ tin rao công khai. Giá và pháp lý do người bán tự khai, chưa được kiểm chứng.
          Số điện thoại không được lưu: bấm vào tin để liên hệ người bán trên trang gốc.
        </div>
        {stale.length > 0 && (
          <div className="banner" role="status">
            {stale.map((s) => (
              <span key={s.id}>
                Nguồn {SOURCE_NAMES[s.id]} đang lỗi, lần lấy thành công gần nhất: {s.lastSuccess ?? 'chưa có'}. {s.count} tin của nguồn này được giữ nguyên.
              </span>
            ))}
          </div>
        )}
        <nav className="tabs" aria-label="Chế độ xem">
          {(Object.keys(TAB_NAMES) as Tab[]).map((t) => (
            <button key={t} className={tab === t ? 'tab on' : 'tab'} onClick={() => setTab(t)} aria-current={tab === t}>
              {TAB_NAMES[t]}
            </button>
          ))}
        </nav>
      </div>

      <main className="container layout">
        {tab !== 'guide' && (
          <FiltersPanel items={data.items} filters={filters} setFilters={setFilters} onExport={exportMarks} onImport={importMarks} />
        )}
        <section className="content">
          {tab === 'list' && (
            <ListingsTable items={filtered} marks={marks} toggle={toggle} today={today} filters={filters} setFilters={setFilters} firstRun={firstRun} />
          )}
          {tab === 'stats' && <Stats items={filtered} meta={data.meta} />}
          {tab === 'guide' && <Guide />}
        </section>
      </main>
    </div>
  );
}

function Guide() {
  return (
    <div className="card guide">
      <h2>Trang này có và không có gì</h2>
      <ul>
        <li><b>Có:</b> giá chào bán, diện tích, giá/m², loại nhà đất, khu vực, pháp lý người bán ghi, ngày đăng, lịch sử giá kể từ khi tin xuất hiện.</li>
        <li><b>Không có số điện thoại / tên người bán.</b> Đây là dữ liệu cá nhân theo Nghị định 13/2023/NĐ-CP. Bấm vào tiêu đề tin để xem trên trang gốc.</li>
        <li><b>Không có thông tin tranh chấp.</b> Không có nguồn công khai nào cho thông tin này.</li>
        <li><b>Quy hoạch:</b> trang chỉ đưa link tới cổng GIS quy hoạch chính thức của Đà Nẵng, không tự kết luận.</li>
      </ul>
      <h2>Trước khi đặt cọc</h2>
      <ol>
        <li>Xem bản gốc Giấy chứng nhận (sổ hồng/sổ đỏ), đối chiếu tên chủ, số thửa, tờ bản đồ với thực địa.</li>
        <li>Tra quy hoạch theo số thửa trên <a href="https://gisportal.danang.gov.vn/sxd/" target="_blank" rel="noopener noreferrer">cổng GIS quy hoạch Đà Nẵng</a> hoặc app TTQH Đà Nẵng, hoặc xin thông tin quy hoạch tại UBND phường/xã.</li>
        <li>Xin trích lục / cung cấp thông tin đất đai tại Văn phòng đăng ký đất đai để biết đất có đang thế chấp, kê biên hay tranh chấp không.</li>
        <li>Hỏi UBND phường/xã và hàng xóm về tranh chấp ranh giới, lối đi.</li>
        <li>Công chứng hợp đồng, tránh giấy tay.</li>
      </ol>
      <p className="note">Trang tổng hợp tin rao cho mục đích tham khảo cá nhân, không phải tư vấn pháp lý hay đầu tư.</p>
    </div>
  );
}

function Stat({ value, label, accent }: { value: number; label: string; accent?: boolean }) {
  return (
    <div>
      <div className={accent ? 'stat-value accent' : 'stat-value'}>{value.toLocaleString('vi-VN')}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
}

function formatUpdated(iso: string): string {
  const d = new Date(iso);
  return Number.isNaN(d.getTime())
    ? iso
    : d.toLocaleString('vi-VN', { weekday: 'short', day: 'numeric', month: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Ho_Chi_Minh' });
}
