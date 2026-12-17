import { Link } from "react-router-dom";
import MedicalDisclaimer from "./MedicalDisclaimer.jsx";

export default function Footer() {
  return (
    <footer className="border-t border-line bg-surface mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10 space-y-6">
        <MedicalDisclaimer compact />
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-soft pt-2">
          <p>
            Fertility Assessment AI — Research &amp; Clinical Decision-Support Prototype (Mohan Babu University, Dept. of CSE Data Science).
          </p>
          <div className="flex gap-5">
            <Link to="/" className="hover:text-ink">Home</Link>
            <Link to="/about" className="hover:text-ink">About &amp; IEEE Architecture</Link>
            <Link to="/login" className="hover:text-ink">Clinician Portal</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
