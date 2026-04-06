import os
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Table, TableStyle
from reportlab.pdfgen import canvas

from app.domain.analysis_result import AnalysisResult
from app.utils.plot_utils import save_line_plot, save_binary_plot
from app.config import REPORTS_DIR, PLOTS_DIR


class ReportGenerator:
    def __init__(self):
        self.output_dir = REPORTS_DIR
        self.plot_dir = PLOTS_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.plot_dir, exist_ok=True)

    def generate_plots(self, result: AnalysisResult, analysis_id: str) -> dict[str, str]:
        pitch_plot = os.path.join(self.plot_dir, f"{analysis_id}_pitch.png")
        energy_plot = os.path.join(self.plot_dir, f"{analysis_id}_energy.png")
        vad_plot = os.path.join(self.plot_dir, f"{analysis_id}_voice_activity.png")

        save_line_plot(
            result.features.pitch_series,
            title="Courbe du pitch",
            ylabel="Hz",
            output_path=pitch_plot
        )

        save_line_plot(
            result.features.energy_series,
            title="Courbe de l'énergie",
            ylabel="RMS",
            output_path=energy_plot
        )

        save_binary_plot(
            result.features.voice_activity_series,
            title="Voix / Silence",
            ylabel="Activité",
            output_path=vad_plot
        )

        return {
            "pitch": pitch_plot,
            "energy": energy_plot,
            "vad": vad_plot
        }

    def _draw_wrapped_text(
        self,
        pdf: canvas.Canvas,
        text: str,
        x: int,
        y: int,
        max_width: int,
        line_height: int = 14
    ):
        words = text.split()
        line = ""

        for word in words:
            test_line = f"{line} {word}".strip()
            if pdf.stringWidth(test_line, "Helvetica", 11) <= max_width:
                line = test_line
            else:
                pdf.drawString(x, y, line)
                y -= line_height
                line = word

        if line:
            pdf.drawString(x, y, line)
            y -= line_height

        return y

    def _draw_table(self, pdf: canvas.Canvas, data, x: int, y: int, col_widths):
        table = Table(data, colWidths=col_widths)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, 0), 8),
        ]))
        table.wrapOn(pdf, 0, 0)
        table.drawOn(pdf, x, y - table._height)
        return y - table._height

    def generate(self, result: AnalysisResult, analysis_id: str) -> str:
        plots = self.generate_plots(result, analysis_id)

        pdf_path = self.output_dir / f"{analysis_id}_report.pdf"
        pdf = canvas.Canvas(str(pdf_path), pagesize=A4)
        width, height = A4

        video_name = Path(result.video_path).name
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        y = height - 40

        pdf.setFont("Helvetica-Bold", 17)
        pdf.drawString(40, y, "Rapport d'analyse vocale")
        y -= 22

        pdf.setFont("Helvetica", 10)
        pdf.drawString(40, y, f"Date de génération : {generated_at}")
        y -= 14
        pdf.drawString(40, y, f"Fichier vidéo : {video_name}")
        y -= 25

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Informations générales")
        y -= 18

        pdf.setFont("Helvetica", 11)
        pdf.drawString(40, y, f"Chemin vidéo : {result.video_path}")
        y -= 16
        pdf.drawString(40, y, f"Audio extrait : {result.extracted_audio_path}")
        y -= 16
        pdf.drawString(40, y, f"Audio traité : {result.processed_audio_path}")
        y -= 16
        pdf.drawString(40, y, f"Fréquence d'échantillonnage : {result.sample_rate} Hz")
        y -= 16
        pdf.drawString(40, y, f"Durée analysée : {result.duration:.2f} sec")
        y -= 26

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Résumé exécutif")
        y -= 18

        pdf.setFont("Helvetica", 11)
        y = self._draw_wrapped_text(pdf, result.get_interpretation(), 40, y, 510)
        y -= 14

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Tableau des scores")
        y -= 14

        score_data = [
            ["Indicateur", "Valeur"],
            ["Clarté", f"{result.clarity_score}/100"],
            ["Engagement", f"{result.engagement_score}/100"],
            ["Score global", f"{result.global_score}/100"],
            ["Emotion dominante", result.dominant_emotion],
        ]
        y = self._draw_table(pdf, score_data, 40, y, [220, 220])
        y -= 24

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Caractéristiques audio principales")
        y -= 14

        feature_data = [
            ["Feature", "Valeur"],
            ["Pitch moyen", f"{result.features.pitch_mean:.2f}"],
            ["Pitch std", f"{result.features.pitch_std:.2f}"],
            ["Énergie moyenne", f"{result.features.energy_mean:.4f}"],
            ["Énergie std", f"{result.features.energy_std:.4f}"],
            ["ZCR moyen", f"{result.features.zcr_mean:.4f}"],
            ["Spectral centroid moyen", f"{result.features.spectral_centroid_mean:.2f}"],
            ["Spectral bandwidth moyen", f"{result.features.spectral_bandwidth_mean:.2f}"],
            ["Voiced ratio", f"{result.features.voiced_ratio:.2f}"],
            ["Silence ratio", f"{result.features.silence_ratio:.2f}"],
            ["Nombre de pauses", str(result.features.pause_count)],
            ["Durée moyenne des pauses", f"{result.features.mean_pause_duration:.2f} sec"],
            ["Durée totale des pauses", f"{result.features.total_pause_duration:.2f} sec"],
        ]
        y = self._draw_table(pdf, feature_data, 40, y, [220, 220])
        y -= 24

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Analyse des pauses")
        y -= 18

        pdf.setFont("Helvetica", 11)

        if result.features.pause_count == 0:
            pause_comment = "Aucune pause significative n'a été détectée."
        elif result.features.mean_pause_duration > 1.2:
            pause_comment = "Les pauses détectées sont plutôt longues, ce qui peut traduire des hésitations ou une perte de fluidité."
        elif result.features.pause_count > 12:
            pause_comment = "Le nombre de pauses est élevé, ce qui peut affecter la continuité de la présentation."
        elif 0.2 <= result.features.mean_pause_duration <= 0.7:
            pause_comment = "Les pauses semblent globalement naturelles et compatibles avec une bonne fluidité pédagogique."
        else:
            pause_comment = "Les pauses sont présentes mais restent modérées."

        y = self._draw_wrapped_text(pdf, pause_comment, 40, y, 510)
        y -= 18
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(40, y, "Recommandations")
        y -= 18

        pdf.setFont("Helvetica", 11)
        for rec in result.get_recommendations():
            y = self._draw_wrapped_text(pdf, f"- {rec}", 50, y, 490)
            y -= 3

        pdf.showPage()
        y = height - 40

        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(40, y, "Graphiques d'analyse")
        y -= 22

        pdf.drawImage(ImageReader(plots["pitch"]), 40, y - 180, width=500, height=180)
        y -= 205

        pdf.drawImage(ImageReader(plots["energy"]), 40, y - 180, width=500, height=180)
        y -= 205

        if y < 170:
            pdf.showPage()
            y = height - 40

        pdf.drawImage(ImageReader(plots["vad"]), 40, y - 140, width=500, height=140)

        pdf.save()
        return str(pdf_path)