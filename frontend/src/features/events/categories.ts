import type { Category } from '../../api/types'

export type CategoryStyle = {
  value: Category
  label: string
  stampClass: string
}

export const CATEGORIES: CategoryStyle[] = [
  { value: 'concert', label: 'Concert', stampClass: 'border-concert text-concert dark:border-concert-light dark:text-concert-light' },
  { value: 'conference', label: 'Conference', stampClass: 'border-conference text-conference dark:border-conference-light dark:text-conference-light' },
  { value: 'sports', label: 'Sports', stampClass: 'border-sports text-sports dark:border-sports-light dark:text-sports-light' },
  { value: 'theatre', label: 'Theatre', stampClass: 'border-theatre text-theatre dark:border-theatre-light dark:text-theatre-light' },
]

export function isCategory(value: string): value is Category {
  return CATEGORIES.some((category) => category.value === value)
}

export function categoryStyle(value: Category): CategoryStyle {
  return CATEGORIES.find((category) => category.value === value) ?? CATEGORIES[0]
}
