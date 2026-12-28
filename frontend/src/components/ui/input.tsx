import * as React from "react"

import { cn } from "@/lib/utils"

function Input({ className, type, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      type={type}
      data-slot="input"
      className={cn(
        "h-12 w-full min-w-0 rounded-md border border-[#C5C6D0] bg-white px-4 py-2 text-body-medium transition-colors outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-body-medium file:text-[#1B1B1F] placeholder:text-[#71737B] focus-visible:border-[#315CAA] focus-visible:ring-2 focus-visible:ring-[#315CAA]/20 disabled:pointer-events-none disabled:cursor-not-allowed disabled:bg-[#F5F3F7] disabled:text-[#71737B] aria-invalid:border-[#BA1A1A] aria-invalid:ring-2 aria-invalid:ring-[#BA1A1A]/20",
        className
      )}
      {...props}
    />
  )
}

export { Input }
