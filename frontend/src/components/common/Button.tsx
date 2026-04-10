import type { ButtonHTMLAttributes, ReactNode } from 'react'

function clsxInline(...args: (string | undefined | false | null)[]): string {
  return args.filter(Boolean).join(' ')
}

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'ghost' | 'danger'
  size?: 'sm' | 'md'
  children: ReactNode
}

export function Button({ variant = 'primary', size = 'md', className, children, ...props }: ButtonProps) {
  const base = 'inline-flex items-center gap-1.5 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed'
  const variants = {
    primary: 'bg-accent hover:bg-accent-hover text-white',
    ghost: 'text-gray-300 hover:bg-surface-tertiary',
    danger: 'text-red-400 hover:bg-red-900/30',
  }
  const sizes = { sm: 'px-2.5 py-1.5 text-sm', md: 'px-4 py-2 text-sm' }

  return (
    <button className={clsxInline(base, variants[variant], sizes[size], className)} {...props}>
      {children}
    </button>
  )
}
