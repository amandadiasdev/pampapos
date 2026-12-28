import * as React from "react"

import { cn } from "@/lib/utils"

function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return (
    <textarea
      data-slot="textarea"
      className={cn(
        "flex field-sizing-content min-h-24 w-full rounded-md border border-[#C5C6D0] bg-white px-4 py-3 text-body-medium transition-colors outline-none placeholder:text-[#71737B] focus-visible:border-[#315CAA] focus-visible:ring-2 focus-visible:ring-[#315CAA]/20 disabled:cursor-not-allowed disabled:bg-[#F5F3F7] disabled:text-[#71737B] aria-invalid:border-[#BA1A1A] aria-invalid:ring-2 aria-invalid:ring-[#BA1A1A]/20",
        className
      )}
      {...props}
    />
  )
}

export { Textarea }
