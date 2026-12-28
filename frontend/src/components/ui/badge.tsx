import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { Slot } from "radix-ui"

import { cn } from "@/lib/utils"

const badgeVariants = cva(
  "group/badge inline-flex w-fit shrink-0 items-center justify-center gap-1 overflow-hidden rounded px-2 py-0.5 text-xs font-medium whitespace-nowrap transition-colors focus-visible:ring-2 focus-visible:ring-[#315CAA]/30 focus-visible:ring-offset-2 [&>svg]:pointer-events-none [&>svg]:size-3!",
  {
    variants: {
      variant: {
        default: "bg-[#E9E7EC] text-[#44474F]",
        secondary: "bg-[#D8E2FF] text-[#0F4491]",
        destructive: "bg-[#FFDAD6] text-[#BA1A1A]",
        outline: "border border-[#C5C6D0] text-[#44474F]",
        ghost: "text-[#44474F] hover:bg-[#F5F3F7]",
        link: "text-primary underline-offset-4 hover:underline",
        success: "bg-[#D6FDE9] text-[#006D3F]",
        warning: "bg-[#FFDDB7] text-[#855400]",
        info: "bg-[#D8E2FF] text-[#0F4491]",
        neutral: "bg-[#F5F3F7] text-[#44474F]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
)

function Badge({
  className,
  variant = "default",
  asChild = false,
  ...props
}: React.ComponentProps<"span"> &
  VariantProps<typeof badgeVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot.Root : "span"

  return (
    <Comp
      data-slot="badge"
      data-variant={variant}
      className={cn(badgeVariants({ variant }), className)}
      {...props}
    />
  )
}

export { Badge, badgeVariants }
