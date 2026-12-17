import Sidebar from "../components/Sidebar.jsx";
import MedicalDisclaimer from "../components/MedicalDisclaimer.jsx";

export default function DashboardLayout({ children }) {
  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-canvas text-ink">
      <Sidebar />
      <main className="flex-1 p-4 sm:p-8 overflow-y-auto max-w-7xl w-full mx-auto space-y-6">
        {children}
        <div className="pt-4">
          <MedicalDisclaimer compact />
        </div>
      </main>
    </div>
  );
}
