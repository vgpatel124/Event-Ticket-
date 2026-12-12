import type { Category } from '../../api/types'
import { CATEGORIES } from './categories'

type CategoryChipsProps = {
  selected: Category | ''
  onSelect: (category: Category | '') => void
}

export function CategoryChips({ selected, onSelect }: CategoryChipsProps) {
  return (
    <div role="group" aria-label="Category" className="flex flex-wrap gap-2">
      {CATEGORIES.map((category) => {
        const isSelected = selected === category.value
        return (
          <button
            key={category.value}
            type="button"
            aria-pressed={isSelected}
            onClick={() => onSelect(isSelected ? '' : category.value)}
            className={`rounded-full border px-4 py-1.5 text-sm font-medium transition ${isSelected ? 'border-white bg-white text-brand-800' : 'border-white/30 text-white hover:bg-white/10'}`}
          >
            {category.label}
          </button>
        )
      })}
    </div>
  )
}
