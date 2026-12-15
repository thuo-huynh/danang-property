// Mirrors crawler/models.py. Fields the crawler leaves empty are omitted from the JSON.

export type SourceId = 'muaban' | 'alonhadat' | 'nhatot' | 'mogi' | 'homedy';
export type PropertyType = 'nha' | 'can_ho' | 'dat' | 'biet_thu' | 'shophouse' | 'khac';
export type Legal = 'so_hong' | 'hdmb' | 'giay_tay' | 'cho_so' | 'khac' | 'unknown';

export interface SourceLink {
  source: SourceId;
  url: string;
}

export interface Listing {
  id: string;
  title: string;
  type: PropertyType;
  price?: number;
  area?: number;
  pricePerM2?: number;
  district?: string;
  ward?: string;
  street?: string;
  legal: Legal;
  bedrooms?: number;
  floors?: number;
  frontage?: number;
  roadWidth?: number;
  direction?: string;
  lat?: number;
  lng?: number;
  sources: SourceLink[];
  postedAt?: string;
  firstSeen: string;
  lastSeen: string;
  status: 'open' | 'closed';
  closedAt?: string;
  priceHistory: [string, number][];
}

export interface SourceStatus {
  id: SourceId;
  ok: boolean;
  lastRun: string;
  lastSuccess: string | null;
  count: number;
  consecutiveFailures: number;
  error: string | null;
}

export interface HistoryPoint {
  date: string;
  open: number;
  new: number;
  closed: number;
  medianPerM2: Record<string, number>;
}

export interface Meta {
  updatedAt: string;
  sources: SourceStatus[];
  history: HistoryPoint[];
}

export const SOURCE_NAMES: Record<SourceId, string> = {
  muaban: 'Muaban', alonhadat: 'Alonhadat', nhatot: 'Nhà Tốt', mogi: 'Mogi', homedy: 'Homedy',
};

export const TYPE_NAMES: Record<PropertyType, string> = {
  nha: 'Nhà', can_ho: 'Căn hộ', dat: 'Đất', biet_thu: 'Biệt thự', shophouse: 'Shophouse', khac: 'Khác',
};

export const LEGAL_NAMES: Record<Legal, string> = {
  so_hong: 'Sổ hồng/đỏ', hdmb: 'HĐ mua bán', giay_tay: 'Giấy tay/vi bằng', cho_so: 'Đang chờ sổ',
  khac: 'Khác', unknown: 'Không ghi',
};

/** Official Đà Nẵng planning lookup (Sở Xây dựng). */
export const PLANNING_URL = 'https://gisportal.danang.gov.vn/sxd/';
