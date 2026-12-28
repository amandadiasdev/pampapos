import { useEffect, useState } from "react";
import {
    Card,
    CardHeader,
    CardTitle,
    CardDescription,
    CardContent,
} from "@/components/ui/card";
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import {
    Dialog,
    DialogContent,
    DialogHeader,
    DialogTitle,
    DialogDescription,
} from "@/components/ui/dialog";
import { listMyProductions, listAdviseeProductions, proofFileUrl, type Production } from "@/services/productions";
import { Loader2, AlertTriangle, FileText } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

interface MyActivitiesProps {
    studentId?: string;
    isAdvisor?: boolean;
    title?: string;
    description?: string;
}

export default function MyActivities({
    studentId = "2026000001",
    isAdvisor = false,
    title,
    description,
}: MyActivitiesProps) {
    const [productions, setProductions] = useState<Production[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [selectedProduction, setSelectedProduction] = useState<Production | null>(null);

    useEffect(() => {
        let isActive = true;

        const fetchProductions = async () => {
            setLoading(true);
            try {
                const data = isAdvisor
                    ? await listAdviseeProductions(studentId)
                    : await listMyProductions(studentId);
                if (isActive) setProductions(data);
            } catch (err: unknown) {
                if (isActive) {
                    const e = err as Error;
                    setError(e.message || "Erro ao carregar atividades.");
                }
            } finally {
                if (isActive) setLoading(false);
            }
        };

        fetchProductions();

        return () => {
            isActive = false;
        };
    }, [studentId, isAdvisor]);

    const renderStatusBadge = (status: string) => {
        switch (status) {
            case "accepted":
            case "aceito":
                return <Badge variant="success">Aceito</Badge>;
            case "rejected":
            case "rejeitado":
                return <Badge variant="destructive">Rejeitado</Badge>;
            case "pending":
            case "pendente":
            default:
                return <Badge variant="neutral">Pendente</Badge>;
        }
    };

    const computeScore = (assessments: Record<string, string | number>) => {
        return assessments.qualis ?? "-";
    };

    return (
        <div className="w-full space-y-4">
            <header>
                <h1 className="text-base font-semibold text-[#1B1B1F]">
                    {title || (isAdvisor ? "Produção dos orientandos" : "Minhas atividades")}
                </h1>
                <p className="text-xs text-[#44474F]">
                    {description || (isAdvisor ? "Acompanhe as produções registradas pelos seus orientandos." : "Acompanhe o status de validação das produções registradas.")}
                </p>
            </header>

            <Card className="border border-[#E9E7EC] bg-white">
                <CardHeader className="p-4">
                    <CardTitle className="text-sm font-semibold text-[#1B1B1F]">
                        {title || (isAdvisor ? "Produção dos orientandos" : "Minhas atividades")}
                    </CardTitle>
                    <CardDescription className="text-xs text-[#44474F]">
                        {description || (isAdvisor ? "Acompanhe as produções registradas pelos seus orientandos." : "Acompanhe o status de validação das produções registradas.")}
                    </CardDescription>
                </CardHeader>
                <CardContent className="p-0">
                    {loading ? (
                        <div className="flex h-32 items-center justify-center text-muted-foreground gap-2">
                            <Loader2 className="size-6 animate-spin" />
                            <span>Carregando produções...</span>
                        </div>
                    ) : error ? (
                        <Alert variant="destructive">
                            <AlertTriangle className="size-4" />
                            <AlertTitle>Erro</AlertTitle>
                            <AlertDescription>{error}</AlertDescription>
                        </Alert>
                    ) : (
                        <div className="overflow-hidden">
                            <Table>
                                <TableHeader className="bg-[#FAF8FD]">
                                    <TableRow>
                                        <TableHead>Título</TableHead>
                                        <TableHead>Ano</TableHead>
                                        <TableHead>Veículo</TableHead>
                                        <TableHead className="text-right">Pontuação</TableHead>
                                        <TableHead className="text-right">Status</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {productions.length === 0 ? (
                                        <TableRow>
                                            <TableCell colSpan={5} className="py-8 text-center text-muted-foreground">
                                                {isAdvisor ? "Nenhuma produção cadastrada." : "Nenhuma atividade cadastrada."}
                                            </TableCell>
                                        </TableRow>
                                    ) : (
                                        productions.map((prod) => (
                                            <TableRow
                                                key={prod.id}
                                                className="cursor-pointer hover:bg-[#FAF8FD]"
                                                onClick={() => setSelectedProduction(prod)}
                                            >
                                                <TableCell className="text-sm font-medium text-[#1B1B1F]">
                                                    {prod.title}
                                                </TableCell>
                                                <TableCell className="tabular-nums">{prod.year}</TableCell>
                                                <TableCell>{prod.venue_id}</TableCell>
                                                <TableCell className="text-right tabular-nums text-muted-foreground">
                                                    {computeScore(prod.assessments)}
                                                </TableCell>
                                                <TableCell className="text-right">
                                                    {renderStatusBadge(prod.status)}
                                                </TableCell>
                                            </TableRow>
                                        ))
                                    )}
                                </TableBody>
                            </Table>
                        </div>
                    )}
                </CardContent>
            </Card>

            <Dialog
                open={selectedProduction !== null}
                onOpenChange={(open) => !open && setSelectedProduction(null)}
            >
                <DialogContent>
                    <DialogHeader>
                        <DialogTitle>{selectedProduction?.title}</DialogTitle>
                        <DialogDescription>
                            Detalhes da produção registrada e situação de validação.
                        </DialogDescription>
                    </DialogHeader>
                    {selectedProduction && (
                        <div className="space-y-4">
                            <div className="flex items-center gap-2">
                                <span className="text-label-large text-muted-foreground">Situação:</span>
                                {renderStatusBadge(selectedProduction.status)}
                            </div>
                            <dl className="space-y-2 text-body-medium">
                                <div className="flex gap-2">
                                    <dt className="text-muted-foreground">Ano:</dt>
                                    <dd className="tabular-nums">{selectedProduction.year}</dd>
                                </div>
                                <div className="flex gap-2">
                                    <dt className="text-muted-foreground">Veículo:</dt>
                                    <dd>{selectedProduction.venue_id}</dd>
                                </div>
                                <div className="flex gap-2">
                                    <dt className="text-muted-foreground">Qualis:</dt>
                                    <dd>{computeScore(selectedProduction.assessments)}</dd>
                                </div>
                                {selectedProduction.observation && (
                                    <div className="flex gap-2">
                                        <dt className="text-muted-foreground">Observação:</dt>
                                        <dd>{selectedProduction.observation}</dd>
                                    </div>
                                )}
                            </dl>
                            {selectedProduction.proof_path && (
                                <a
                                    href={proofFileUrl(selectedProduction.id)}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="inline-flex items-center gap-2 text-body-medium text-primary underline"
                                >
                                    <FileText size={18} />
                                    Abrir comprovante
                                </a>
                            )}
                            {selectedProduction.justification && (
                                <Alert variant="destructive">
                                    <AlertTitle>Motivo da rejeição</AlertTitle>
                                    <AlertDescription>{selectedProduction.justification}</AlertDescription>
                                </Alert>
                            )}
                        </div>
                    )}
                </DialogContent>
            </Dialog>
        </div>
    );
}
