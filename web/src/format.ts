const TY = 1_000_000_000;
const TRIEU = 1_000_000;

function trim(n: number, digits: number): string {
  return n.toLocaleString('vi-VN', { maximumFractionDigits: digits });
}

/** 3_250_000_000 -> "3,25 tỷ"; 850_000_000 -> "850 triệu". */
export function formatPrice(v?: number): string {
  if (v == null) return 'Thỏa thuận';
  if (v >= TY) return `${trim(v / TY, 2)} tỷ`;
  return `${trim(v / TRIEU, 0)} triệu`;
}

/** Price per m² in triệu: 45_300_000 -> "45,3 tr/m²". */
export function formatPerM2(v?: number): string {
  if (v == null) return '–';
  return `${trim(v / TRIEU, 1)} tr/m²`;
}

export function formatArea(v?: number): string {
  return v == null ? '–' : `${trim(v, 1)} m²`;
}

/** Days between an ISO date and today, in Vietnam time. */
export function daysSince(isoDate: string, today: Date): number {
  const d = new Date(`${isoDate}T00:00:00+07:00`);
  return Math.floor((today.getTime() - d.getTime()) / 86_400_000);
}

export function formatDay(iso?: string): string {
  if (!iso) return '–';
  const [y, m, d] = iso.split('-');
  return `${d}/${m}/${y}`;
}

export function mapsUrl(lat?: number, lng?: number, query?: string): string {
  if (lat != null && lng != null) return `https://www.google.com/maps?q=${lat},${lng}`;
  return `https://www.google.com/maps/search/${encodeURIComponent(query ?? '')}`;
}
