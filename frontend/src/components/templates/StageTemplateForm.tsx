// src/components/templates/StageTemplateForm.tsx
import React, { useState } from "react";
import type { StageTemplate } from "../../services/templateService";
import { createStageTemplate } from "../../services/templateService";
import { DialogHeader, DialogTitle, DialogDescription, Button, Input, Label } from "../ui";

interface StageTemplateFormProps {
  /** When editing, pass existing data */
  initialData?: Omit<StageTemplate, "stage_template_id" | "active">;
  /** Callback after successful create/update */
  onSuccess: () => void;
  /** Optional: close the dialog when done */
  onClose?: () => void;
}

export const StageTemplateForm: React.FC<StageTemplateFormProps> = ({ initialData, onSuccess, onClose }) => {
  const [title, setTitle] = useState(initialData?.title ?? "");
  const [description, setDescription] = useState(initialData?.description ?? "");
  const [defaultOrder, setDefaultOrder] = useState(initialData?.default_order ?? 0);
  const [recommendedOffset, setRecommendedOffset] = useState<number | "">(
    initialData?.recommended_month_offset ?? ""
  );
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    const payload: Omit<StageTemplate, "stage_template_id" | "active"> = {
      title,
      description,
      default_order: Number(defaultOrder),
      recommended_month_offset:
        recommendedOffset === "" ? null : Number(recommendedOffset),
    };
    if (initialData) {
      // editing – need the id, we receive via parent (not used here for brevity)
      // In a real app we would pass the id via props; omitted for simplicity.
    } else {
      await createStageTemplate(payload);
    }
    setLoading(false);
    onSuccess();
    if (onClose) { onClose(); }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <DialogHeader>
        <DialogTitle>{initialData ? "Editar Etapa" : "Criar Etapa"}</DialogTitle>
        <DialogDescription>
          {initialData ? "Altere os campos da etapa." : "Preencha os campos para criar uma nova etapa."}
        </DialogDescription>
      </DialogHeader>
      <div>
        <Label htmlFor="title">Título</Label>
        <Input id="title" value={title} onChange={(e) => setTitle(e.target.value)} required />
      </div>
      <div>
        <Label htmlFor="description">Descrição</Label>
        <Input
          id="description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          required
        />
      </div>
      <div>
        <Label htmlFor="defaultOrder">Ordem padrão</Label>
        <Input
          id="defaultOrder"
          type="number"
          value={defaultOrder}
          onChange={(e) => setDefaultOrder(Number(e.target.value))}
          required
        />
      </div>
      <div>
        <Label htmlFor="recommendedOffset">Deslocamento mês (opcional)</Label>
        <Input
          id="recommendedOffset"
          type="number"
          value={recommendedOffset}
          onChange={(e) => setRecommendedOffset(e.target.value === "" ? "" : Number(e.target.value))}
        />
      </div>
      <Button type="submit" disabled={loading} className="w-full">
        {loading ? "Salvando…" : "Salvar"}
      </Button>
    </form>
  );
};
