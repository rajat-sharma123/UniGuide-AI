import React, { useState } from "react";
import { LifeBuoy, Menu, X } from "lucide-react";
import { UniGuideLogo } from "./Logo";

export function Navbar({ currentPage, onNavigate, onOpenUrgent, hasActiveReferral }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { id: "landing", label: "Home" },
    { id: "checkin", label: "Support Check-in" },
    { id: "tracking", label: hasActiveReferral ? "Track Referral" : "Referral Lookup" },
    { id: "tech", label: "Technical Demo" },
  ];

  const handleNav = (id) => {
    onNavigate(id);
    setMobileOpen(false);
  };

  return (
    <header className="sticky top-0 z-40 bg-[#F7F9F7]/90 backdrop-blur-md border-b border-[#122B3E]/10">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <button
          type="button"
          onClick={() => handleNav("landing")}
          className="text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-[#16856B] rounded-lg"
        >
          <UniGuideLogo />
        </button>

        <nav className="hidden md:flex items-center gap-1" aria-label="Primary navigation">
          {navItems.map((item) => {
            const active =
              currentPage === item.id ||
              (item.id === "checkin" && ["analysis", "pathway", "consent"].includes(currentPage));
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleNav(item.id)}
                className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
                  active
                    ? "bg-[#DCEDE5] text-[#122B3E] font-semibold"
                    : "text-[#122B3E]/75 hover:bg-[#DCEDE5]/50 hover:text-[#122B3E]"
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={onOpenUrgent}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-50 border border-amber-300 text-amber-900 text-xs sm:text-sm font-semibold hover:bg-amber-100 transition shadow-sm"
          >
            <LifeBuoy className="w-4 h-4 text-amber-700" />
            <span>Urgent Help</span>
          </button>

          <button
            type="button"
            onClick={() => setMobileOpen(!mobileOpen)}
            className="md:hidden p-2 rounded-xl text-[#122B3E] hover:bg-[#DCEDE5]/60 transition"
            aria-label="Toggle navigation menu"
          >
            {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-[#122B3E]/10 bg-white px-4 py-3 space-y-1">
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => handleNav(item.id)}
              className={`block w-full text-left px-3.5 py-2.5 rounded-xl text-sm font-medium ${
                currentPage === item.id
                  ? "bg-[#DCEDE5] text-[#122B3E] font-semibold"
                  : "text-[#122B3E]/80 hover:bg-[#F7F9F7]"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      )}
    </header>
  );
}
