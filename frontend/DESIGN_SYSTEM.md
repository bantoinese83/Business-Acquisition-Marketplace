# Design System Documentation

## Overview
This document outlines the design system for the BizAcquire application, ensuring consistency across all UI components.

## Design Tokens

### Colors

#### Primary Colors
- **Primary-50**: `#f0f9ff` - Lightest background
- **Primary-100**: `#e0f2fe` - Light background
- **Primary-200**: `#bae6fd` - Lighter accent
- **Primary-300**: `#7dd3fc` - Light accent
- **Primary-400**: `#38bdf8` - Medium accent
- **Primary-500**: `#0ea5e9` - Base primary
- **Primary-600**: `#0284c7` - **Primary action color** (buttons, links)
- **Primary-700**: `#0369a1` - Hover states
- **Primary-800**: `#075985` - Darker variants
- **Primary-900**: `#0c4a6e` - Darkest variant

#### Gray Scale
- **Gray-50**: `#f9fafb` - Lightest background
- **Gray-100**: `#f3f4f6` - Light background
- **Gray-200**: `#e5e7eb` - Borders
- **Gray-300**: `#d1d5db` - Input borders
- **Gray-400**: `#9ca3af` - Placeholder text
- **Gray-500**: `#6b7280` - Secondary text
- **Gray-600**: `#4b5563` - Body text
- **Gray-700**: `#374151` - Headings
- **Gray-800**: `#1f2937` - Dark text
- **Gray-900**: `#111827` - Darkest text

#### Semantic Colors
- **Success**: Green shades for positive actions
- **Error**: Red shades for errors and warnings
- **Warning**: Yellow shades for cautions

### Typography

#### Font Family
```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
```

#### Font Sizes
- **xs**: 0.75rem (12px) - Small labels, captions
- **sm**: 0.875rem (14px) - Secondary text, buttons
- **base**: 1rem (16px) - Body text
- **lg**: 1.125rem (18px) - Large body text
- **xl**: 1.25rem (20px) - Small headings
- **2xl**: 1.5rem (24px) - Section headings
- **3xl**: 1.875rem (30px) - Page headings
- **4xl**: 2.25rem (36px) - Hero headings
- **5xl**: 3rem (48px) - Large hero headings
- **6xl**: 3.75rem (60px) - Extra large headings

#### Font Weights
- **normal**: 400 - Body text
- **medium**: 500 - Buttons, emphasis
- **semibold**: 600 - Headings, labels
- **bold**: 700 - Strong emphasis

### Spacing

Consistent spacing scale using multiples of 4px:
- **xs**: 0.25rem (4px)
- **sm**: 0.5rem (8px)
- **md**: 1rem (16px)
- **lg**: 1.5rem (24px)
- **xl**: 2rem (32px)
- **2xl**: 3rem (48px)
- **3xl**: 4rem (64px)
- **4xl**: 6rem (96px)

### Border Radius

- **sm**: 0.25rem (4px) - Small elements
- **md**: 0.375rem (6px) - Inputs, small cards
- **lg**: 0.5rem (8px) - **Standard** (buttons, cards)
- **xl**: 0.75rem (12px) - Large cards
- **2xl**: 1rem (16px) - Extra large elements
- **full**: 9999px - Pills, badges

### Shadows

- **sm**: Subtle elevation
- **md**: **Standard** (cards, dropdowns)
- **lg**: High elevation (modals)
- **xl**: Maximum elevation

### Transitions

- **fast**: 100ms - Hover states
- **default**: 150ms - **Standard transitions**
- **slow**: 300ms - Complex animations

## Component Standards

### Buttons

#### Variants
1. **Primary**: Main actions (use `primary-600` background)
2. **Secondary**: Secondary actions (gray background)
3. **Outline**: Tertiary actions (transparent with border)

#### Sizes
- **sm**: Small buttons (px-3 py-1.5 text-sm)
- **md**: **Standard** (px-4 py-2 text-sm)
- **lg**: Large buttons (px-6 py-3 text-base)

#### Usage
```tsx
<Button variant="primary" size="md">Get Started</Button>
```

### Cards

#### Padding Options
- **sm**: p-4
- **md**: p-6 (standard)
- **lg**: p-8

#### Shadow Options
- **sm**: Subtle
- **md**: Standard
- **lg**: Prominent

### Icons

Use the centralized `Icon` component for consistency:
```tsx
<Icon name="shield" size={24} className="text-primary-600" />
```

Available icons: `shield`, `search`, `users`, `check`, `x`, `menu`, `close`, `arrow-right`, `arrow-left`

## Usage Guidelines

### Color Usage
- ✅ **Always use** `primary-*` colors instead of `blue-*`
- ✅ **Always use** design tokens from `tailwind.config.js`
- ❌ **Never** hardcode color values like `#0284c7`
- ❌ **Never** mix `blue-*` and `primary-*` colors

### Typography
- ✅ Use semantic HTML (`h1`, `h2`, `p`, etc.)
- ✅ Follow the font size scale
- ✅ Use consistent font weights

### Spacing
- ✅ Use the spacing scale (xs, sm, md, lg, xl, etc.)
- ✅ Maintain consistent padding/margins
- ❌ Avoid arbitrary values like `p-7` or `m-13`

### Components
- ✅ Use standardized UI components (`Button`, `Card`, `Input`, `Badge`)
- ✅ Reuse components instead of creating new ones
- ✅ Follow component prop patterns

## Consistency Checklist

When creating or updating components:

- [ ] Uses design tokens (primary-*, gray-*)
- [ ] Follows typography scale
- [ ] Uses consistent spacing scale
- [ ] Uses standardized border radius
- [ ] Implements proper hover/focus states
- [ ] Includes accessibility attributes (aria-labels, roles)
- [ ] Uses Icon component for icons
- [ ] Follows Button/Card/Input component patterns
- [ ] Responsive design (mobile-first)
- [ ] Consistent transition timing

## Migration Notes

### Replaced Hardcoded Colors
- `blue-600` → `primary-600`
- `blue-700` → `primary-700`
- `blue-100` → `primary-100`
- `blue-50` → `primary-50`

### Standardized Components
- All buttons now use `<Button>` component
- All cards use `<Card>` component
- All icons use `<Icon>` component
- All inputs use `<Input>` component

### Updated Border Radius
- Standardized to `rounded-lg` (8px) for buttons and cards
- `rounded-md` (6px) for inputs
- `rounded-full` for badges and pills

