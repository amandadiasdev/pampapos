import { useState, useEffect, type FormEvent } from "react";
import {
    Card,
    CardHeader,
    CardTitle,
    CardDescription,
    CardContent,
    CardFooter,
} from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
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
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Loader2, CheckCircle2, XCircle, Search } from "lucide-react";
import FileDropzone from "@/components/FileDropzone";
import {
    createVenue,
    listQualisLevels,
    listVenues,
    registerProduction,
    lookupByDoi,
    type Venue,
} from "@/services/productions";

interface RegisterProductionProps {
    studentId?: string;
}

const QUALIS_NOT_APPLICABLE = "none";

export default function RegisterProduction({ studentId = "2026000001" }: RegisterProductionProps) {
    const [venues, setVenues] = useState<Venue[]>([]);
    const [qualisLevels, setQualisLevels] = useState<string[]>([]);
    const [loadingVenues, setLoadingVenues] = useState(true);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isLookingUp, setIsLookingUp] = useState(false);
    const [isCreatingVenue, setIsCreatingVenue] = useState(false);
    const [isCreateVenueOpen, setIsCreateVenueOpen] = useState(false);

    const [doi, setDoi] = useState("");
    const [title, setTitle] = useState("");
    const [year, setYear] = useState<number>(new Date().getFullYear());
    const [venueId, setVenueId] = useState("");
    const [detectedVenueName, setDetectedVenueName] = useState("");
    const [detectedVenueIssn, setDetectedVenueIssn] = useState("");
    const [venueKind, setVenueKind] = useState("journal");
    const [venueQualis, setVenueQualis] = useState("");
    const [venueObservation, setVenueObservation] = useState("");
    const [proofFile, setProofFile] = useState<File | null>(null);
    const [observation, setObservation] = useState("");
    const [productionAssessments, setProductionAssessments] = useState<Record<string, number>>({});

    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);

    useEffect(() => {
        Promise.all([listVenues(), listQualisLevels()])
            .then(([loadedVenues, loadedQualisLevels]) => {
                setVenues(loadedVenues);
                setQualisLevels(loadedQualisLevels);
            })
            .catch(() => setError("Erro ao carregar veículos. Tente novamente mais tarde."))
            .finally(() => setLoadingVenues(false));
    }, []);

    async function handleLookup() {
        if (!doi.trim()) return;
        setIsLookingUp(true);
        setError(null);
        try {
            const result = await lookupByDoi(doi.trim());
            if (result.title) setTitle(result.title);
            if (result.year) setYear(result.year);
            setProductionAssessments(result.production_assessments ?? {});

            if (result.venue_id) {
                setVenueId(result.venue_id);
                setDetectedVenueName("");
                setDetectedVenueIssn("");
            } else {
                setVenueId("");
                setDetectedVenueName(result.venue_name ?? "");
                setDetectedVenueIssn(result.issn ?? "");
                setError(
                    result.venue_name
                        ? `O veículo "${result.venue_name}" ainda não foi cadastrado. Cadastre o veículo aqui ou selecione outro da lista.`
                        : "Não foi possível identificar o veículo. Selecione um da lista.",
                );
                if (result.venue_name) {
                    setIsCreateVenueOpen(true);
                }
            }
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Erro ao buscar dados do DOI.");
        } finally {
            setIsLookingUp(false);
        }
    }

    async function handleCreateDetectedVenue(e: FormEvent) {
        e.preventDefault();
        setError(null);

        if (!detectedVenueName.trim()) {
            setError("Informe o nome do veículo.");
            return;
        }

        if (!venueQualis) {
            setError("Selecione o Qualis do veículo ou 'Não aplicável'.");
            return;
        }

        setIsCreatingVenue(true);
        try {
            const qualis = venueQualis === QUALIS_NOT_APPLICABLE ? "" : venueQualis;
            const createdVenue = await createVenue({
                name: detectedVenueName.trim(),
                kind: venueKind,
                issn: detectedVenueIssn.trim(),
                qualis,
                observation: qualis ? "" : venueObservation.trim(),
            });
            const loadedVenues = await listVenues();
            setVenues(loadedVenues);
            setVenueId(createdVenue.venue_id);
            setIsCreateVenueOpen(false);
            setVenueQualis("");
            setVenueObservation("");
            setSuccess(false);
            setError(null);
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Erro ao cadastrar veículo.");
        } finally {
            setIsCreatingVenue(false);
        }
    }

    async function handleSubmit(e: FormEvent) {
        e.preventDefault();
        setError(null);
        setSuccess(false);

        if (!proofFile) {
            setError("Anexe o arquivo do comprovante.");
            return;
        }

        setIsSubmitting(true);
        try {
            await registerProduction({
                student_id: studentId,
                title,
                year,
                venue_id: venueId,
                observation,
                production_assessments: productionAssessments,
                proof: proofFile,
            });
            setSuccess(true);
            setDoi("");
            setTitle("");
            setVenueId("");
            setProofFile(null);
            setObservation("");
            setProductionAssessments({});
            setYear(new Date().getFullYear());
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Ocorreu um erro inesperado.");
        } finally {
            setIsSubmitting(false);
        }
    }

    const detectedMetrics = Object.entries(productionAssessments);
    const canSubmit = Boolean(title.trim() && year && venueId && proofFile) && !isSubmitting && !loadingVenues;

    return (
        <div className="w-full p-6">
            <Card>
                <CardHeader>
                    <CardTitle>Cadastrar atividade creditável</CardTitle>
                    <CardDescription>
                        Informe o DOI para preencher automaticamente, ou cadastre manualmente uma atividade creditável
                        (artigo, software, patente).
                    </CardDescription>
                </CardHeader>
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
                                    Sua atividade foi registrada e está pendente de validação pela coordenação.
                                </AlertDescription>
                            </Alert>
                        )}

                        <div className="grid gap-2">
                            <Label htmlFor="doi">DOI (preenchimento automático)</Label>
                            <div className="flex gap-2">
                                <Input
                                    id="doi"
                                    value={doi}
                                    onChange={(e) => setDoi(e.target.value)}
                                    placeholder="Ex: 10.1145/3597503.3623316"
                                />
                                <Button
                                    type="button"
                                    variant="secondary"
                                    onClick={handleLookup}
                                    disabled={isLookingUp || doi.trim() === ""}
                                >
                                    {isLookingUp ? (
                                        <Loader2 className="size-4 animate-spin" />
                                    ) : (
                                        <Search className="size-4" />
                                    )}
                                    Buscar
                                </Button>
                            </div>
                        </div>

                        <div className="grid gap-2">
                            <Label htmlFor="title">
                                Título da produção <span className="text-destructive">*</span>
                            </Label>
                            <Input
                                id="title"
                                required
                                value={title}
                                onChange={(e) => setTitle(e.target.value)}
                                placeholder="Ex: An experimental study on software engineering agents"
                            />
                        </div>

                        <div className="grid gap-2">
                            <Label htmlFor="year">Ano de Publicação / Submissão</Label>
                            <Input
                                id="year"
                                type="number"
                                required
                                value={year}
                                onChange={(e) => setYear(Number(e.target.value))}
                                placeholder="Ex: 2026"
                            />
                        </div>

                        <div className="grid gap-2">
                            <Label htmlFor="venue">Veículo</Label>
                            <Select value={venueId} onValueChange={setVenueId} required disabled={loadingVenues}>
                                <SelectTrigger id="venue">
                                    <SelectValue placeholder="Selecione o veículo na lista" />
                                </SelectTrigger>
                                <SelectContent>
                                    {venues.map((v) => (
                                        <SelectItem key={v.venue_id} value={v.venue_id}>
                                            {v.name}
                                        </SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                            {detectedVenueName && !venueId && (
                                <Button type="button" variant="outline" onClick={() => setIsCreateVenueOpen(true)}>
                                    Cadastrar veículo detectado
                                </Button>
                            )}
                        </div>

                        <div className="grid gap-2">
                            <Label>
                                Comprovante (PDF ou imagem) <span className="text-destructive">*</span>
                            </Label>
                            <FileDropzone file={proofFile} onFileSelect={setProofFile} accept=".pdf,.png,.jpg,.jpeg" />
                        </div>

                        {detectedMetrics.length > 0 && (
                            <div className="grid gap-2">
                                <Label>Métricas detectadas (por produção)</Label>
                                <p className="text-body-small text-muted-foreground">
                                    {detectedMetrics.map(([metric, value]) => `${metric}: ${value}`).join(" · ")}
                                </p>
                            </div>
                        )}

                        <div className="grid gap-2">
                            <Label htmlFor="observation">Observação</Label>
                            <Textarea
                                id="observation"
                                value={observation}
                                onChange={(e) => setObservation(e.target.value)}
                                placeholder="Ex: artigo vinculado ao tema da dissertação e aceito em evento com revisão por pares."
                            />
                        </div>
                    </CardContent>
                    <CardFooter className="justify-end">
                        <Button type="submit" disabled={!canSubmit}>
                            {isSubmitting && <Loader2 className="mr-2 size-4 animate-spin" />}
                            Cadastrar atividade
                        </Button>
                    </CardFooter>
                </form>
            </Card>

            <Dialog open={isCreateVenueOpen} onOpenChange={setIsCreateVenueOpen}>
                <DialogContent>
                    <DialogHeader>
                        <DialogTitle>Cadastrar veículo detectado</DialogTitle>
                        <DialogDescription>
                            Cadastre o veículo identificado pelo DOI para selecioná-lo nesta produção.
                        </DialogDescription>
                    </DialogHeader>

                    <form onSubmit={handleCreateDetectedVenue}>
                        <CardContent className="space-y-4">
                            <div className="grid gap-2">
                                <Label htmlFor="detected-venue-name">Nome do veículo</Label>
                                <Input
                                    id="detected-venue-name"
                                    value={detectedVenueName}
                                    onChange={(e) => setDetectedVenueName(e.target.value)}
                                    placeholder="Ex: Brazilian Symposium on Software Engineering"
                                />
                            </div>

                            <div className="grid gap-2">
                                <Label htmlFor="detected-venue-kind">Tipo</Label>
                                <Select value={venueKind} onValueChange={setVenueKind}>
                                    <SelectTrigger id="detected-venue-kind">
                                        <SelectValue />
                                    </SelectTrigger>
                                    <SelectContent>
                                        <SelectItem value="journal">Periódico</SelectItem>
                                        <SelectItem value="event">Evento</SelectItem>
                                    </SelectContent>
                                </Select>
                            </div>

                            <div className="grid gap-2">
                                <Label htmlFor="detected-venue-issn">ISSN</Label>
                                <Input
                                    id="detected-venue-issn"
                                    value={detectedVenueIssn}
                                    onChange={(e) => setDetectedVenueIssn(e.target.value)}
                                    placeholder="Ex: 1234-5678"
                                />
                            </div>

                            <div className="grid gap-2">
                                <Label htmlFor="detected-venue-qualis">Qualis</Label>
                                <Select value={venueQualis} onValueChange={setVenueQualis}>
                                    <SelectTrigger id="detected-venue-qualis">
                                        <SelectValue placeholder="Selecione o Qualis" />
                                    </SelectTrigger>
                                    <SelectContent>
                                        {qualisLevels.map((level) => (
                                            <SelectItem key={level} value={level}>
                                                {level}
                                            </SelectItem>
                                        ))}
                                        <SelectItem value={QUALIS_NOT_APPLICABLE}>Não aplicável</SelectItem>
                                    </SelectContent>
                                </Select>
                            </div>

                            {venueQualis === QUALIS_NOT_APPLICABLE && (
                                <div className="grid gap-2">
                                    <Label htmlFor="detected-venue-observation">Observações</Label>
                                    <Textarea
                                        id="detected-venue-observation"
                                        value={venueObservation}
                                        onChange={(e) => setVenueObservation(e.target.value)}
                                        placeholder="Ex: veículo técnico sem classificação Qualis no quadriênio vigente."
                                    />
                                </div>
                            )}
                        </CardContent>

                        <DialogFooter>
                            <Button type="button" variant="ghost" onClick={() => setIsCreateVenueOpen(false)}>
                                Cancelar
                            </Button>
                            <Button type="submit" disabled={isCreatingVenue}>
                                {isCreatingVenue && <Loader2 className="mr-2 size-4 animate-spin" />}
                                Cadastrar e selecionar
                            </Button>
                        </DialogFooter>
                    </form>
                </DialogContent>
            </Dialog>
        </div>
    );
}
