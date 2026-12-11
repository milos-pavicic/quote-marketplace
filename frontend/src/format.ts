import type { RoofType } from './api/types'

const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

// Money arrives as decimal strings; Number() is fine here because it's only for display.
export function formatMoney(value: string): string {
  return dollars.format(Number(value))
}

export function formatPricePerWatt(value: string): string {
  return `${formatMoney(value)}/W`
}

export function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('en-US')
}

export const roofTypeLabels: Record<RoofType, string> = {
  asphalt_shingle: 'Asphalt shingle',
  metal: 'Metal',
  tile: 'Tile',
  flat: 'Flat',
}

export function formatRoofType(value: RoofType): string {
  return roofTypeLabels[value]
}
