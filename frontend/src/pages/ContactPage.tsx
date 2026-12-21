import React, { useState } from "react";
import { Mail, PhoneCall, Send } from "lucide-react";
import { api } from "../lib/api";

export const ContactPage: React.FC = () => {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [feedbackType, setFeedbackType] = useState("correction");
  const [message, setMessage] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await api.submitFeedback({
        feedback_type: feedbackType,
        reporter_name: name,
        reporter_email: email || undefined,
        message,
      });
      setSubmitted(true);
      setName("");
      setEmail("");
      setMessage("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit message.");
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6">
      <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
        Contact & Citizen Corrections
      </h1>
      <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
        Report outdated hospital details, suggest missing government directories, or reach official Telangana healthcare helplines.
      </p>

      <div className="mt-8 grid gap-8 md:grid-cols-5">
        <div className="space-y-4 md:col-span-2">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="font-bold text-slate-900 dark:text-white">Official Government Helplines</h2>
            <ul className="mt-4 space-y-3 text-sm text-slate-600 dark:text-slate-300">
              <li className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>Telangana Aarogyasri / EHS: <strong>104</strong></span>
              </li>
              <li className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>Ayushman Bharat PM-JAY: <strong>14555</strong></span>
              </li>
              <li className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>CGHS 24x7 Helpline: <strong>1800-208-8900</strong></span>
              </li>
              <li className="flex items-center gap-2">
                <Mail className="h-4 w-4 text-teal-600" />
                <span>EHS Grievance: <strong>ehftg@aarogyasri.gov.in</strong></span>
              </li>
            </ul>
          </div>
        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 md:col-span-3 dark:border-slate-800 dark:bg-slate-900"
        >
          <h2 className="text-lg font-bold text-slate-900 dark:text-white">Send Feedback or Correction</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="text-xs font-semibold">Your Name</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="text-xs font-semibold">Email (optional)</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
          </div>

          <div>
            <label className="text-xs font-semibold">Category</label>
            <select
              value={feedbackType}
              onChange={(e) => setFeedbackType(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="correction">Hospital Data Correction</option>
              <option value="outdated_info">Outdated Scheme Status</option>
              <option value="new_hospital">Suggest Official Source / Hospital</option>
              <option value="general">General Feedback</option>
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold">Message</label>
            <textarea
              required
              rows={4}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Include hospital name, district, and the details you observed..."
              className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
          </div>

          {error && <p className="text-xs text-rose-600">{error}</p>}
          {submitted && (
            <p className="text-xs font-semibold text-emerald-600">
              Submitted successfully! Our verification team will review your feedback.
            </p>
          )}

          <button
            type="submit"
            className="inline-flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-700"
          >
            <Send className="h-4 w-4" />
            <span>Submit Feedback</span>
          </button>
        </form>
      </div>
    </div>
  );
};
