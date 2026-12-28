import { useRef, useState, type DragEvent } from "react";
import { UploadCloud, FileText, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface FileDropzoneProps {
    file: File | null;
    onFileSelect: (file: File | null) => void;
    accept?: string;
}

export default function FileDropzone({ file, onFileSelect, accept }: FileDropzoneProps) {
    const inputRef = useRef<HTMLInputElement>(null);
    const [isDragging, setIsDragging] = useState(false);

    function handleDrop(event: DragEvent<HTMLDivElement>) {
        event.preventDefault();
        setIsDragging(false);
        const droppedFile = event.dataTransfer.files?.[0] ?? null;
        if (droppedFile) onFileSelect(droppedFile);
    }

    return (
        <div className="grid gap-2">
            <div
                onDragOver={(event) => {
                    event.preventDefault();
                    setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={handleDrop}
                className={cn(
                    "flex flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed p-8 transition-colors",
                    isDragging ? "border-primary bg-primary/5" : "border-border",
                )}
            >
                <UploadCloud className="size-8 text-primary" />
                <p className="text-body-medium text-muted-foreground">Arraste o arquivo aqui</p>
                <span className="text-label-small text-muted-foreground">ou</span>
                <Button type="button" onClick={() => inputRef.current?.click()}>
                    Procurar
                </Button>
                <input
                    ref={inputRef}
                    type="file"
                    accept={accept}
                    className="sr-only"
                    onChange={(event) => onFileSelect(event.target.files?.[0] ?? null)}
                />
            </div>

            {file && (
                <div className="flex items-center gap-2 rounded-sm border border-border bg-card p-3">
                    <FileText className="size-4 shrink-0 text-primary" />
                    <span className="text-body-small flex-1 truncate text-foreground">{file.name}</span>
                    <Button
                        type="button"
                        variant="ghost"
                        size="icon-xs"
                        onClick={() => onFileSelect(null)}
                        aria-label="Remover arquivo"
                    >
                        <X className="size-4" />
                    </Button>
                </div>
            )}
        </div>
    );
}
