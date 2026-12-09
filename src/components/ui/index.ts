/*
 * The design system's components. Read docs/DESIGN.md before using or adding one.
 * If none fits, extend one here; don't write a one-off in a screen.
 */
export { Page } from './Page'
export { PageHeader } from './PageHeader'
export { Button, ButtonLink, IconButton } from './Button'
export { buttonClass, type ButtonSize, type ButtonVariant } from './buttonClass'
export { Card, CardHeader, Inset, RowGroup } from './Card'
export { SectionLabel } from './SectionLabel'
export { ListRow } from './ListRow'
export { Badge, Chip, ChipGroup, DifficultyDot } from './Badge'
export { CheckMark } from './CheckMark'
export { StatLine, type Stat } from './StatLine'
export { ProgressBar, ProgressRing } from './Progress'
export { Segmented, TextTabs } from './Tabs'
export { Select, TextField } from './TextField'
export { Sheet, ConfirmSheet } from './Sheet'
export { Switch } from './Switch'
export { EmptyState } from './EmptyState'
export { Toast } from './Toast'
export { SessionHeader } from './SessionHeader'
export { OptionButton, type OptionState } from './OptionButton'

/**
 * Deprecated, re-exported so old imports keep compiling until their screens migrate.
 * Old names that clash with a canonical component (Card, SectionLabel, ProgressBar, Segmented,
 * TextTabs, Chip) are imported from './legacy' directly by the screens that still use them.
 */
export { DifficultyBadge, PatternChip, PillChoice } from './legacy'
