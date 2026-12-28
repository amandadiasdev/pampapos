import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { Slot } from "radix-ui"

import { cn } from "@/lib/utils"

const buttonVariants = cva(
  "group/button inline-flex shrink-0 cursor-pointer select-none items-center justify-center gap-1.5 rounded font-medium whitespace-nowrap transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[#315CAA]/30 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
  {
    variants: {
      variant: {
        default: "bg-[#315CAA] text-white hover:bg-[#274d91]",
        secondary: "bg-[#D8E2FF] text-[#0F4491] hover:bg-[#c4d0f5]",
        elevated: "border border-[#E9E7EC] bg-white text-[#315CAA] hover:bg-[#F5F3F7]",
        outline: "border border-[#C5C6D0] bg-white text-[#1B1B1F] hover:bg-[#F5F3F7]",
        ghost: "bg-transparent text-[#44474F] hover:bg-[#F5F3F7] hover:text-[#1B1B1F]",
        destructive: "bg-[#BA1A1A] text-white hover:bg-[#9a1414] focus-visible:ring-[#BA1A1A]/30",
        brand: "bg-[#E1730A] text-white hover:bg-[#c96608]",
        link: "text-primary underline-offset-4 hover:underline disabled:bg-transparent",
      },
      size: {
        default: "h-11 px-4 text-base",
        xs: "h-9 px-3 text-sm [&_svg:not([class*='size-'])]:size-4",
        sm: "h-10 px-3 text-sm",
        lg: "h-12 px-6 text-base",
        icon: "size-11",
        "icon-xs": "size-9 [&_svg:not([class*='size-'])]:size-4",
        "icon-sm": "size-10",
        "icon-lg": "size-12 [&_svg:not([class*='size-'])]:size-6",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)

function Button({
  className,
  variant = "default",
  size = "default",
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : "button"

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
