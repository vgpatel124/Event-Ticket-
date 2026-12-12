import type { Category } from '../../api/types'

export type CategoryStyle = {
  value: Category
  label: string
  stampClass: string
}

export const CATEGORIES: CategoryStyle[] = [
  { value: 'concert', label: 'Concert', stampClass: 'border-concert text-concert' },
  { value: 'conference', label: 'Conference', stampClass: 'border-conference text-conference' },
  { value: 'sports', label: 'Sports', stampClass: 'border-sports text-sports' },
  { value: 'theatre', label: 'Theatre', stampClass: 'border-theatre text-theatre' },
]

export function isCategory(value: string): value is Category {
  return CATEGORIES.some((category) => category.value === value)
}

export function categoryStyle(value: Category): CategoryStyle {
  return CATEGORIES.find((category) => category.value === value) ?? CATEGORIES[0]
}
