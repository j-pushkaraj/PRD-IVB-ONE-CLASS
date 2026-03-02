// import { Link, useLocation } from 'react-router-dom'
// import { LogOut } from 'lucide-react'

// export default function Navigation() {
//   const location = useLocation()

//   const navItems = [
//     { label: 'Home', path: '/' },
//     { label: 'Camera', path: '/camera' },
//     { label: 'Dataset', path: '/dataset' },
//     { label: 'Training', path: '#' },
//     { label: 'Inspection', path: '#' },
//   ]

//   return (
//     <nav className="fixed top-0 left-0 right-0 z-50 bg-gray-950/80 backdrop-blur-md border-b border-gray-800">
//       <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
//         <div className="flex items-center gap-8">
//           <div className="flex items-center gap-3">
//             <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg flex items-center justify-center">
//               <span className="text-white font-bold text-sm">P</span>
//             </div>
//             <span className="text-xl font-bold">PRD-IVB</span>
//           </div>

//           <div className="hidden md:flex gap-1">
//             {navItems.map((item) => (
//               <Link
//                 key={item.label}
//                 to={item.path}
//                 className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
//                   location.pathname === item.path
//                     ? 'bg-gray-800 text-white'
//                     : 'text-gray-400 hover:text-white hover:bg-gray-800/50'
//                 }`}
//               >
//                 {item.label}
//               </Link>
//             ))}
//           </div>
//         </div>

//         <button className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm text-gray-300 hover:text-white hover:bg-gray-800">
//           <LogOut className="w-4 h-4" />
//           Exit System
//         </button>
//       </div>
//     </nav>
//   )
// }







import { Link, useLocation } from "react-router-dom";
import { LogOut } from "lucide-react";

export default function Navigation() {
  const location = useLocation();

  const navItems = [
    { label: "Home", path: "/" },
    { label: "Camera", path: "/camera" },
    { label: "Dataset", path: "/dataset" },
    { label: "Inspection", path: "/inspection" },
  ];

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-gray-950/80 backdrop-blur-md border-b border-gray-800">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        
        {/* LOGO */}
        <div className="flex items-center gap-8">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">P</span>
            </div>
            <span className="text-xl font-bold text-white">PRD-IVB</span>
          </div>

          {/* NAV LINKS */}
          <div className="hidden md:flex gap-1">
            {navItems.map((item) => {
              const isActive = location.pathname === item.path;

              return (
                <Link
                  key={item.label}
                  to={item.path}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all
                    ${
                      isActive
                        ? "bg-gray-800 text-white"
                        : "text-gray-400 hover:text-white hover:bg-gray-800/50"
                    }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </div>
        </div>

        {/* EXIT BUTTON */}
        <button
          onClick={() => window.location.reload()}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm text-gray-300 hover:text-white hover:bg-gray-800"
        >
          <LogOut className="w-4 h-4" />
          Exit System
        </button>
      </div>
    </nav>
  );
}