import type { Legal, Listing, PropertyType, SourceId } from './types';
import type { Marks } from './marks';
import { daysSince } from './format';

export type MarkFilter = 'all' | 'star' | 'seen';
export type SortKey = 'newest' | 'price_asc' | 'price_desc' | 'perm2_asc' | 'area_desc' | 'drop';

export interface Filters {
  q: string;
  types: PropertyType[];
  districts: string[];
  legal: Legal[];
  sources: SourceId[];
  priceMin: number; // tỷ, 0 = no limit
  priceMax: number; // tỷ, 0 = no limit
  areaMin: number; // m²
  areaMax: number; // m²
  hideNoPrice: boolean;
  dropped: boolean; // asking price went down since first seen
  newWithin: number; // days, 0 = any
  mark: MarkFilter;
  showHidden: boolean;
  showClosed: boolean;
  sort: SortKey;
}

export const DEFAULT_FILTERS: Filters = {
  q: '', types: [], districts: [], legal: [], sources: [], priceMin: 0, priceMax: 0, areaMin: 0,
  areaMax: 0, hideNoPrice: false, dropped: false, newWithin: 0, mark: 'all', showHidden: false,
  showClosed: false, sort: 'newest',
};

const LIST_KEYS = ['types', 'districts', 'legal', 'sources'] as const;
const NUM_KEYS = ['priceMin', 'priceMax', 'areaMin', 'areaMax', 'newWithin'] as const;
const SORTS: SortKey[] = ['newest', 'price_asc', 'price_desc', 'perm2_asc', 'area_desc', 'drop'];

/** Filters live in the URL query so a filtered view can be bookmarked or shared. */
export function filtersFromQuery(search: string): Filters {
  const p = new URLSearchParams(search);
  const f: Filters = { ...DEFAULT_FILTERS };
  for (const key of LIST_KEYS) {
    const v = p.get(key);
    if (v) (f[key] as string[]) = v.split(',').filter(Boolean);
  }
  for (const key of NUM_KEYS) {
    const v = Number(p.get(key));
    if (p.has(key) && !Number.isNaN(v)) f[key] = v;
  }
  f.q = p.get('q') ?? '';
  f.hideNoPrice = p.get('noprice') === 'hide';
  f.dropped = p.get('dropped') === '1';
  f.showHidden = p.get('hidden') === '1';
  f.showClosed = p.get('closed') === '1';
  const mark = p.get('mark');
  if (mark === 'star' || mark === 'seen') f.mark = mark;
  const sort = p.get('sort') as SortKey | null;
  if (sort && SORTS.includes(sort)) f.sort = sort;
  return f;
}

export function filtersToQuery(f: Filters): string {
  const p = new URLSearchParams();
  if (f.q) p.set('q', f.q);
  for (const key of LIST_KEYS) if (f[key].length) p.set(key, f[key].join(','));
  for (const key of NUM_KEYS) if (f[key]) p.set(key, String(f[key]));
  if (f.hideNoPrice) p.set('noprice', 'hide');
  if (f.dropped) p.set('dropped', '1');
  if (f.mark !== 'all') p.set('mark', f.mark);
  if (f.showHidden) p.set('hidden', '1');
  if (f.showClosed) p.set('closed', '1');
  if (f.sort !== 'newest') p.set('sort', f.sort);
  const s = p.toString();
  return s ? `?${s}` : '';
}

/** How much the asking price fell since first seen, as a fraction (0.1 = 10 %). */
export function priceDrop(x: Listing): number {
  const h = x.priceHistory;
  if (h.length < 2) return 0;
  const first = h[0][1];
  const last = h[h.length - 1][1];
  return first > last ? (first - last) / first : 0;
}

const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/gi, 'd').toLowerCase();

export function applyFilters(items: Listing[], f: Filters, marks: Marks, today: Date): Listing[] {
  const q = fold(f.q.trim());
  const TY = 1_000_000_000;
  const out = items.filter((x) => {
    if (!f.showClosed && x.status !== 'open') return false;
    const m = marks[x.id];
    if (!f.showHidden && m === 'hidden') return false;
    if (f.mark === 'star' && m !== 'star') return false;
    if (f.mark === 'seen' && m !== 'seen') return false;
    if (q && !fold(`${x.title} ${x.street ?? ''} ${x.ward ?? ''} ${x.district ?? ''}`).includes(q)) return false;
    if (f.types.length && !f.types.includes(x.type)) return false;
    if (f.districts.length && !(x.district && f.districts.includes(x.district))) return false;
    if (f.legal.length && !f.legal.includes(x.legal)) return false;
    if (f.sources.length && !x.sources.some((s) => f.sources.includes(s.source))) return false;
    if (x.price == null) {
      if (f.hideNoPrice || f.priceMin || f.priceMax) return false;
    } else {
      if (f.priceMin && x.price < f.priceMin * TY) return false;
      if (f.priceMax && x.price > f.priceMax * TY) return false;
    }
    if ((f.areaMin || f.areaMax) && x.area == null) return false;
    if (f.areaMin && x.area! < f.areaMin) return false;
    if (f.areaMax && x.area! > f.areaMax) return false;
    if (f.dropped && priceDrop(x) <= 0) return false;
    if (f.newWithin && daysSince(x.firstSeen, today) >= f.newWithin) return false;
    return true;
  });
  const BIG = Number.MAX_SAFE_INTEGER;
  out.sort((a, b) => {
    switch (f.sort) {
      case 'price_asc': return (a.price ?? BIG) - (b.price ?? BIG);
      case 'price_desc': return (b.price ?? -1) - (a.price ?? -1);
      case 'perm2_asc': return (a.pricePerM2 ?? BIG) - (b.pricePerM2 ?? BIG);
      case 'area_desc': return (b.area ?? -1) - (a.area ?? -1);
      case 'drop': return priceDrop(b) - priceDrop(a);
      default:
        return b.firstSeen.localeCompare(a.firstSeen) || (b.postedAt ?? '').localeCompare(a.postedAt ?? '');
    }
  });
  return out;
}
