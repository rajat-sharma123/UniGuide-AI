import React from "react";

export function UniGuideLogo({ compact = false }) {
  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <svg
        width="36"
        height="36"
        viewBox="0 0 36 36"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <rect width="36" height="36" rx="10" fill="#122B3E" />
        <path
          d="M10 25C10 19.5 14 18 18 18C22 18 26 16.5 26 11"
          stroke="#DCEDE5"
          strokeWidth="2.6"
          strokeLinecap="round"
        />
        <circle cx="10" cy="25" r="3" fill="#16856B" stroke="#F7F9F7" strokeWidth="1.5" />
        <circle cx="26" cy="11" r="3.4" fill="#16856B" stroke="#F7F9F7" strokeWidth="1.5" />
        <path
          d="M18 14.5L18 21.5"
          stroke="#16856B"
          strokeWidth="2"
          strokeLinecap="round"
          strokeDasharray="2 3"
        />
      </svg>
      {!compact && (
        <div className="flex flex-col leading-none">
          <span className="text-[17px] font-bold tracking-tight text-[#122B3E]">
            UniGuide <span className="text-[#16856B]">AI</span>
          </span>
          <span className="text-[10.5px] font-medium tracking-wide text-[#122B3E]/60 mt-0.5">
            STUDENT SUPPORT NAVIGATION
          </span>
        </div>
      )}
    </div>
  );
}
