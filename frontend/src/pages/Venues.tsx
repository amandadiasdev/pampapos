import { useEffect, useState, type FormEvent } from "react";
import { useSearchParams } from "react-router-dom";

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { CheckCircle2, CirclePlus, Loader2, XCircle } from "lucide-react";
import { createVenue, listQualisLevels, listVenues, updateVenue, type Venue } from "@/services/productions";

const QUALIS_NOT_APPLICABLE = "none";
const KIND_LABELS: Record<string, string> = { journal: "Periódico", event: "Evento" };

export default function Venues() {
  const [venues, setVenues] = useState<Venue[]>([]);
  const [qualisLevels, setQualisLevels] = useState<string[]>([]);
  const [loadingVenues, setLoadingVenues] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isCreateVenueOpen, setIsCreateVenueOpen] = useState(false);
  const [editingVenue, setEditingVenue] = useState<Venue | null>(null);

  const [name, setName] = useState("");
  const [kind, setKind] = useState("journal");
  const [issn, setIssn] = useState("");
  const [qualis, setQualis] = useState("");
  const [observation, setObservation] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [searchParams, setSearchParams] = useSearchParams();
  const isAddingFromQuery = searchParams.get("add") === "1";

  async function loadVenues() {
    try {
      const loadedVenues = await listVenues();
      setVenues(loadedVenues);
    } catch {
      setError("Erro ao carregar veículos. Tente novamente mais tarde.");
    } finally {
      setLoadingVenues(false);
    }
  }

  useEffect(() => {
    let active = true;

    async function loadInitialVenues() {
      try {
        const [loadedVenues, loadedQualisLevels] = await Promise.all([listVenues(), listQualisLevels()]);
        if (active) {
          setVenues(loadedVenues);
          setQualisLevels(loadedQualisLevels);
        }
      } catch {
        if (active) {
          setError("Erro ao carregar veículos. Tente novamente mais tarde.");
        }
      } finally {
        if (active) {
          setLoadingVenues(false);
        }
      }
    }

    void loadInitialVenues();

    return () => {
      active = false;
    };
  }, []);

  function venueQualis(venue: Venue): string {
    const storedValue = venue.assessments.qualis;
    return typeof storedValue === "string" ? storedValue : "";
  }

  function resetForm() {
    setName("");
    setKind("journal");
    setIssn("");
    setQualis("");
    setObservation("");
  }

  function closeModal() {
    setIsCreateVenueOpen(false);
    setEditingVenue(null);
    if (isAddingFromQuery) {
      setSearchParams({}, { replace: true });
    }
  }

  function openCreateVenue() {
    setEditingVenue(null);
    resetForm();
    setIsCreateVenueOpen(true);
  }

  function openEditVenue(venue: Venue) {
    setEditingVenue(venue);
    setName(venue.name);
    setKind(venue.kind);
    setIssn(venue.issn);
    setQualis(venueQualis(venue) || QUALIS_NOT_APPLICABLE);
    setObservation(venue.observation);
    setError(null);
    setSuccess(false);
    setIsCreateVenueOpen(true);
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(false);

    if (!name.trim()) {
      setError("Informe o nome do veículo.");
      return;
    }
    if (!qualis) {
      setError("Selecione o Qualis do veículo ou 'Não aplicável'.");
      return;
    }

    setIsSubmitting(true);
    const qualisValue = qualis === QUALIS_NOT_APPLICABLE ? "" : qualis;
    const observationValue = qualisValue ? "" : observation.trim();
    const venuePayload = {
      name: name.trim(),
      kind,
      issn: issn.trim(),
      qualis: qualisValue,
      observation: observationValue,
    };

    try {
      if (editingVenue) {
        await updateVenue(editingVenue.venue_id, venuePayload);
      } else {
        await createVenue(venuePayload);
      }

      await loadVenues();
      setSuccess(true);
      setTimeout(() => {
        setSuccess(false);
        closeModal();
      }, 1500);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Erro ao cadastrar veículo.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="w-full space-y-4">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold text-[#1B1B1F]">Veículos acadêmicos</h1>
          <p className="text-xs text-[#44474F]">Periódicos e eventos usados na avaliação de produções.</p>
        </div>
        <Button className="shrink-0" onClick={openCreateVenue}>
          <CirclePlus className="mr-2 size-4" />
          Novo veículo
        </Button>
      </header>

      <Card className="border border-[#E9E7EC] bg-white">
        <CardHeader className="flex flex-col gap-3 p-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <CardTitle className="text-sm font-semibold text-[#1B1B1F]">Veículos cadastrados</CardTitle>
            <CardDescription className="text-xs text-[#44474F]">Discentes consultam essa lista para associar produção ao veículo correto.</CardDescription>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          {loadingVenues ? (
            <p className="text-body-medium text-muted-foreground">Carregando veículos...</p>
          ) : venues.length === 0 ? (
            <p className="text-body-medium text-muted-foreground">Nenhum veículo cadastrado.</p>
          ) : (
            <ul className="divide-y divide-[#F5F3F7]">
              {venues.map((venue) => (
                <li key={venue.venue_id} className="flex items-center justify-between gap-2 px-4 py-3 hover:bg-[#FAF8FD]">
                  <div className="grid">
                    <span className="text-body-medium text-foreground">{venue.name}</span>
                    <span className="text-body-small text-muted-foreground">
                      {KIND_LABELS[venue.kind] ?? venue.kind}
                      {venue.issn ? ` · ISSN ${venue.issn}` : ""}
                    </span>
                    {venue.observation && (
                      <span className="text-body-small text-muted-foreground">
                        {venue.observation}
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    {venue.assessments.qualis && (
                      <Badge variant="secondary">Qualis {venue.assessments.qualis}</Badge>
                    )}
                    <Button variant="outline" size="sm" onClick={() => openEditVenue(venue)}>
                      Editar
                    </Button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={isCreateVenueOpen || isAddingFromQuery}
        onOpenChange={(open) => {
          setIsCreateVenueOpen(open);
          if (!open) {
            setError(null);
            setSuccess(false);
            resetForm();
            setEditingVenue(null);
            if (isAddingFromQuery) {
              setSearchParams({}, { replace: true });
            }
          }
        }}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{editingVenue ? "Editar veículo" : "Cadastrar veículo"}</DialogTitle>
            <DialogDescription>
              Área da coordenação. Cadastre ou atualize periódicos e eventos com seu Qualis, para que os discentes possam
              associá-los às produções.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleSubmit}>
            <CardContent className="space-y-4">
              {error && (
                <Alert variant="destructive">
                  <XCircle className="size-4" />
                  <AlertTitle>Atenção</AlertTitle>
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              {success && (
                <Alert className="bg-success-bg text-success-foreground">
                  <CheckCircle2 className="size-4" />
                  <AlertTitle>Sucesso</AlertTitle>
                  <AlertDescription>
                    {editingVenue
                      ? "Veículo atualizado e disponível para seleção."
                      : "Veículo cadastrado e disponível para seleção."}
                  </AlertDescription>
                </Alert>
              )}

              <div className="grid gap-2">
                <Label htmlFor="name">
                  Nome do veículo <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Ex: Journal of Logic Programming"
                />
              </div>

              <div className="grid gap-2">
                <Label htmlFor="kind">Tipo</Label>
                <Select value={kind} onValueChange={setKind}>
                  <SelectTrigger id="kind">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="journal">Periódico</SelectItem>
                    <SelectItem value="event">Evento</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="grid gap-2">
                <Label htmlFor="issn">ISSN (opcional)</Label>
                <Input
                  id="issn"
                  value={issn}
                  onChange={(e) => setIssn(e.target.value)}
                  placeholder="1234-5678"
                />
              </div>

              <div className="grid gap-2">
                <Label htmlFor="qualis">
                  Qualis <span className="text-destructive">*</span>
                </Label>
                <Select value={qualis} onValueChange={setQualis}>
                  <SelectTrigger id="qualis">
                    <SelectValue placeholder="Selecione o Qualis" />
                  </SelectTrigger>
                  <SelectContent>
                    {qualisLevels.map((band) => (
                      <SelectItem key={band} value={band}>
                        {band}
                      </SelectItem>
                    ))}
                    <SelectItem value={QUALIS_NOT_APPLICABLE}>Não aplicável</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {qualis === QUALIS_NOT_APPLICABLE && (
                <div className="grid gap-2">
                  <Label htmlFor="venue-observation">Observações</Label>
                  <Textarea
                    id="venue-observation"
                    value={observation}
                    onChange={(e) => setObservation(e.target.value)}
                    placeholder="Explique por que o veículo não tem Qualis (ex: periódico novo, ainda não classificado pela CAPES)."
                  />
                </div>
              )}
            </CardContent>
            <DialogFooter>
                <Button variant="ghost" onClick={closeModal} type="button">
                Cancelar
                </Button>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting && <Loader2 className="mr-2 size-4 animate-spin" />}
                {editingVenue ? "Salvar alterações" : "Cadastrar veículo"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
