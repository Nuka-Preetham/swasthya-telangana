import React, { useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { ThemeProvider } from "./context/ThemeContext";
import { LanguageProvider } from "./i18n/LanguageContext";
import { Navbar } from "./components/Navbar";
import { Footer } from "./components/Footer";
import { HospitalSummary } from "./types";

import { HomePage } from "./pages/HomePage";
import { AISearchPage } from "./pages/AISearchPage";
import { ExploreHospitalsPage } from "./pages/ExploreHospitalsPage";
import { HospitalDetailsPage } from "./pages/HospitalDetailsPage";
import { SchemesPage } from "./pages/SchemesPage";
import { SchemeDetailsPage } from "./pages/SchemeDetailsPage";
import { DistrictExplorerPage } from "./pages/DistrictExplorerPage";
import { CompareHospitalsPage } from "./pages/CompareHospitalsPage";
import { VerificationCentrePage } from "./pages/VerificationCentrePage";
import { AdminDashboardPage } from "./pages/AdminDashboardPage";
import { AboutPage } from "./pages/AboutPage";
import { ContactPage } from "./pages/ContactPage";

export const AppShell: React.FC = () => {
  const [compareList, setCompareList] = useState<HospitalSummary[]>([]);

  const toggleCompare = (hospital: HospitalSummary) => {
    setCompareList((prev) => {
      if (prev.some((h) => h.id === hospital.id)) {
        return prev.filter((h) => h.id !== hospital.id);
      }
      if (prev.length >= 4) {
        return [...prev.slice(1), hospital];
      }
      return [...prev, hospital];
    });
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <Navbar compareCount={compareList.length} />
      <main className="flex-1">
        <Routes>
          <Route
            path="/"
            element={<HomePage compareList={compareList} onToggleCompare={toggleCompare} />}
          />
          <Route
            path="/ai-search"
            element={<AISearchPage compareList={compareList} onToggleCompare={toggleCompare} />}
          />
          <Route
            path="/hospitals"
            element={<ExploreHospitalsPage compareList={compareList} onToggleCompare={toggleCompare} />}
          />
          <Route
            path="/hospitals/:id"
            element={<HospitalDetailsPage compareList={compareList} onToggleCompare={toggleCompare} />}
          />
          <Route path="/schemes" element={<SchemesPage />} />
          <Route path="/schemes/:slug" element={<SchemeDetailsPage />} />
          <Route path="/districts" element={<DistrictExplorerPage />} />
          <Route
            path="/compare"
            element={
              <CompareHospitalsPage
                compareList={compareList}
                onRemoveCompare={(id) => setCompareList((p) => p.filter((x) => x.id !== id))}
                onClearCompare={() => setCompareList([])}
              />
            }
          />
          <Route path="/verification-centre" element={<VerificationCentrePage />} />
          <Route path="/admin" element={<AdminDashboardPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
};

export function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <BrowserRouter>
          <AppShell />
        </BrowserRouter>
      </LanguageProvider>
    </ThemeProvider>
  );
}

export default App;
