import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Cpu, Database, FileText, Loader2, ShieldAlert, AlertTriangle } from "lucide-react";
import { api, backendUrl } from "../api/client";

export function TechnicalDemoPage() {
  const [info, setInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api
      .modelInfo()
      .then((data) => {
        if (active) {
          setInfo(data);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (active) {
          setError(err.message || "Failed to load ML technical metrics.");
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-16 flex items-center justify-center gap-2 text-[#122B3E]">
        <Loader2 className="w-5 h-5 animate-spin text-[#16856B]" />
        <span>Loading live model evaluation artifacts...</span>
      </div>
    );
  }

  if (error || !info) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="rounded-2xl bg-red-50 border border-red-200 p-6 text-red-800">{error}</div>
      </div>
    );
  }

  const meta = info.model_metadata || {};
  const metrics = info.metrics || {};
  const testMetrics = metrics.test_metrics || {};
  const comp = metrics.validation_comparison || [];
  const manifest = info.dataset_manifest || {};
  const perLabel = metrics.per_label_test_metrics || {};

  const chartData = comp.map((row) => ({
    name: row.model_name.replace(" (Balanced)", "").replace(" (Calibrated)", ""),
    "Val Macro F1": Number((row.val_macro_f1 * 100).toFixed(1)),
    "Val Top-1 Acc": Number((row.val_top1_primary_accuracy * 100).toFixed(1)),
  }));

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 sm:py-10 space-y-8">
      <div className="rounded-3xl bg-[#122B3E] text-white p-7 sm:p-10 space-y-3">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-xs font-semibold text-[#DCEDE5]">
          <Cpu className="w-3.5 h-3.5" />
          <span>Hackathon Judge Technical Demonstration — Live Generated Reports</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold">UniGuide AI ML Architecture & Evaluation</h1>
        <p className="text-sm text-white/80 max-w-3xl">
          All numbers, comparison tables, dataset counts, and confusion matrices below are loaded directly from
          persisted training outputs (`models/model_metadata.json`, `reports/metrics.json`, and
          `data/dataset_manifest.json`) — nothing is hardcoded.
        </p>
      </div>

      {/* Top KPI Cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl bg-white border border-[#122B3E]/10 p-5 shadow-card">
          <div className="text-xs font-semibold text-[#122B3E]/60">Selected Model</div>
          <div className="text-lg font-bold text-[#122B3E] mt-1">{meta.selected_model}</div>
          <div className="text-xs text-[#16856B] mt-1">
            Threshold: {meta.optimal_threshold} • Vocab: {meta.tfidf_vocabulary_size?.toLocaleString()}
          </div>
        </div>

        <div className="rounded-2xl bg-white border border-[#122B3E]/10 p-5 shadow-card">
          <div className="text-xs font-semibold text-[#122B3E]/60">Held-Out Test Macro F1</div>
          <div className="text-2xl font-extrabold text-[#16856B] mt-1">
            {((testMetrics.macro_f1 || 0) * 100).toFixed(1)}%
          </div>
          <div className="text-xs text-[#122B3E]/65 mt-1">
            Micro F1: {((testMetrics.micro_f1 || 0) * 100).toFixed(1)}% • Hamming Loss: {testMetrics.hamming_loss}
          </div>
        </div>

        <div className="rounded-2xl bg-white border border-[#122B3E]/10 p-5 shadow-card">
          <div className="text-xs font-semibold text-[#122B3E]/60">Top-1 Primary Accuracy</div>
          <div className="text-2xl font-extrabold text-[#122B3E] mt-1">
            {((testMetrics.accuracy_top1_primary || 0) * 100).toFixed(1)}%
          </div>
          <div className="text-xs text-[#122B3E]/65 mt-1">
            Exact-Match Multi-Label: {((testMetrics.exact_match_accuracy || 0) * 100).toFixed(1)}%
          </div>
        </div>

        <div className="rounded-2xl bg-white border border-[#122B3E]/10 p-5 shadow-card">
          <div className="text-xs font-semibold text-[#122B3E]/60">Leakage-Safe Splits</div>
          <div className="text-2xl font-extrabold text-[#122B3E] mt-1">
            {metrics.split_sizes?.total?.toLocaleString()} rows
          </div>
          <div className="text-xs text-[#122B3E]/65 mt-1">
            Train {metrics.split_sizes?.train} / Val {metrics.split_sizes?.val} / Test {metrics.split_sizes?.test}
          </div>
        </div>
      </div>

      {/* Model Comparison Chart + Table */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-4">
          <h2 className="text-lg font-bold text-[#122B3E]">Validation Model Comparison (%)</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 20, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5ECE8" />
                <XAxis type="number" domain={[0, 100]} />
                <YAxis type="category" dataKey="name" width={135} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="Val Macro F1" fill="#16856B" radius={[0, 6, 6, 0]} />
                <Bar dataKey="Val Top-1 Acc" fill="#122B3E" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-6 rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-4 overflow-x-auto">
          <h2 className="text-lg font-bold text-[#122B3E]">Per-Category Held-Out Test Performance</h2>
          <table className="w-full text-left text-xs sm:text-sm">
            <thead>
              <tr className="border-b border-[#122B3E]/10 text-[#122B3E]/65">
                <th className="py-2 pr-3">Category</th>
                <th className="py-2 px-2">Prec</th>
                <th className="py-2 px-2">Rec</th>
                <th className="py-2 px-2">F1</th>
                <th className="py-2 pl-2 text-right">Support</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(perLabel).map(([cat, vals]) => (
                <tr key={cat} className="border-b border-[#122B3E]/5">
                  <td className="py-2.5 pr-3 font-medium text-[#122B3E]">{cat}</td>
                  <td className="py-2.5 px-2">{vals.precision.toFixed(3)}</td>
                  <td className="py-2.5 px-2">{vals.recall.toFixed(3)}</td>
                  <td className="py-2.5 px-2 font-semibold text-[#16856B]">{vals.f1.toFixed(3)}</td>
                  <td className="py-2.5 pl-2 text-right">{vals.support}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Generated Visual Artifacts */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-3">
          <h3 className="text-base font-bold text-[#122B3E]">Held-Out Test Confusion Matrix</h3>
          <img
            src={backendUrl(info.report_assets?.confusion_matrix)}
            alt="Held-out test confusion matrix"
            className="w-full rounded-xl border border-[#122B3E]/10"
          />
        </div>
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-3">
          <h3 className="text-base font-bold text-[#122B3E]">Corpus Category Distribution</h3>
          <img
            src={backendUrl(info.report_assets?.class_distribution)}
            alt="Corpus category distribution"
            className="w-full rounded-xl border border-[#122B3E]/10"
          />
        </div>
      </div>

      {/* Dataset Provenance */}
      <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-6 sm:p-8 shadow-card space-y-4">
        <div className="flex items-center gap-2">
          <Database className="w-5 h-5 text-[#16856B]" />
          <h2 className="text-lg font-bold text-[#122B3E]">
            Physically Downloaded Public Datasets ({manifest.source_datasets?.length || 0})
          </h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-[#122B3E]/10 text-[#122B3E]/65">
                <th className="py-2 pr-3">Dataset</th>
                <th className="py-2 px-2">License</th>
                <th className="py-2 px-2 text-right">Raw Rows</th>
                <th className="py-2 px-2 text-right">Used</th>
                <th className="py-2 pl-3">Key Limitation</th>
              </tr>
            </thead>
            <tbody>
              {manifest.source_datasets?.map((ds) => (
                <tr key={ds.name} className="border-b border-[#122B3E]/5 align-top">
                  <td className="py-2.5 pr-3 font-medium text-[#122B3E]">{ds.name}</td>
                  <td className="py-2.5 px-2">{ds.license}</td>
                  <td className="py-2.5 px-2 text-right">{ds.raw_records?.toLocaleString()}</td>
                  <td className="py-2.5 px-2 text-right font-semibold text-[#16856B]">{ds.selected_records}</td>
                  <td className="py-2.5 pl-3 text-[#122B3E]/70">{ds.limitations}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Limitations & Architecture */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-3">
          <div className="flex items-center gap-2 font-bold text-[#122B3E]">
            <ShieldAlert className="w-5 h-5 text-amber-700" />
            <h2>Documented Model Limitations</h2>
          </div>
          <ul className="space-y-2 text-xs sm:text-sm text-[#122B3E]/80 list-disc pl-5">
            <li>{manifest.unsupported_categories_note}</li>
            <li>
              Composite corpus combines university complaints with public domain-specific Q&A corpora; domain register
              differences can affect probability scores on terse inputs.
            </li>
            <li>
              Only {manifest.multi_label_records || 0} corpus records have native simultaneous multi-labels; multi-need
              predictions rely on independent One-vs-Rest decision boundaries plus manual confirmation.
            </li>
          </ul>
        </div>

        <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-6 shadow-card space-y-3">
          <div className="flex items-center gap-2 font-bold text-[#122B3E]">
            <FileText className="w-5 h-5 text-[#16856B]" />
            <h2>ML Pipeline & Architecture</h2>
          </div>
          <p className="text-xs sm:text-sm text-[#122B3E]/80 leading-relaxed">
            <strong>Preprocessing:</strong> PII scrubbing, negation-preserving contraction & spelling normalization,
            deduplication, and <code>StratifiedGroupKFold</code> group-aware splitting (preventing paraphrase leakage).
            <br />
            <strong>Features & Model:</strong> Word TF-IDF (1–2 grams) + Char-WB TF-IDF (3–5 grams){" "}
            <code>FeatureUnion</code> fed into <code>OneVsRestClassifier</code>, tuned via 5-fold CV and thresholded
            on validation Macro F1.
          </p>
          <div className="rounded-xl bg-[#F7F9F7] p-3 text-xs text-[#122B3E]/75 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
            <span>{info.responsible_ai_notice}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
