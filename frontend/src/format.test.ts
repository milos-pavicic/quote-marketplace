import { describe, expect, it } from 'vitest'

import { formatMoney, formatPricePerWatt } from './format'

describe('format', () => {
  it('formats API decimal strings as dollars', () => {
    expect(formatMoney('24500.00')).toBe('$24,500.00')
  })

  it('formats price per watt with two decimals', () => {
    expect(formatPricePerWatt('2.8')).toBe('$2.80/W')
  })
})
