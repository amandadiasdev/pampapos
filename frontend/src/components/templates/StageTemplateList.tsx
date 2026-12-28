// src/components/templates/StageTemplateList.tsx
import React, { useEffect, useState, useCallback } from "react";
import { fetchStageTemplates, deactivateStageTemplate, type StageTemplate } from "../../services/templateService";
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell, Button, Dialog, DialogTrigger, DialogContent, DialogHeader, DialogTitle } from "../ui";
import { StageTemplateForm } from "./StageTemplateForm";

export const StageTemplateList: React.FC<{ onSelect?: (stage: StageTemplate) => void }> = ({ onSelect }) => {
  const [templates, setTemplates] = useState<StageTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshKey, setRefreshKey] = useState(0);

  const refresh = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  useEffect(() => {
    let active = true;

    async function load() {
      const data = await fetchStageTemplates();
      if (active) {
        setTemplates(data);
        setLoading(false);
      }
    }

    void load();

    return () => {
      active = false;
    };
  }, [refreshKey]);

  const handleDeactivate = async (id: string) => {
    await deactivateStageTemplate(id);
    setLoading(true);
    refresh();
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-primary">Etapas (Stage Templates)</h2>
        <Dialog>
          <DialogTrigger asChild>
            <Button>+ Nova Etapa</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Criar Etapa</DialogTitle>
            </DialogHeader>
            <StageTemplateForm onSuccess={() => { setLoading(true); refresh(); }} />
          </DialogContent>
        </Dialog>
      </div>
      {loading ? (
        <p>Carregando...</p>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Título</TableHead>
              <TableHead>Ordem</TableHead>
              <TableHead>Ativo</TableHead>
              <TableHead className="text-right">Ações</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {templates.map((t) => (
              <TableRow
                key={t.stage_template_id}
                onClick={() => {
                  if (onSelect) { onSelect(t); }
                }}
                className="cursor-pointer hover:bg-muted/50"
              >
                <TableCell>{t.title}</TableCell>
                <TableCell>{t.default_order}</TableCell>
                <TableCell>{t.active ? "Sim" : "Não"}</TableCell>
                <TableCell className="text-right">
                  {!t.active && (
                    <Button variant="outline" size="sm" onClick={(e) => { e.stopPropagation(); void handleDeactivate(t.stage_template_id); }}>
                      Desativar
                    </Button>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
};
