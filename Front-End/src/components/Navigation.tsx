import { Link, useLocation } from "react-router-dom";
import { User, Home, Info, BookOpen, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import brainLogo from "@/assets/brain-logo.png";

const Navigation = () => {
  const location = useLocation();
  const isAuthenticated = localStorage.getItem('user'); // Mock authentication check

  const navItems = [
    { path: "/", label: "Home", icon: Home },
    { path: "/about", label: "About", icon: Info },
    { path: "/guide", label: "Guide", icon: BookOpen },
  ];

  return (
    <nav className="bg-card border-b border-card-border shadow-corporate-sm">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-3">
            <img src={brainLogo} alt="AI Brain Logo" className="h-10 w-10" />
            <span className="text-xl font-bold font-heading text-foreground">
              SUMM<span className="text-primary">A</span>R<span className="text-primary">I</span>ZER
            </span>
          </Link>

          {/* Navigation Links */}
          <div className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              
              return (
                <Link key={item.path} to={item.path}>
                  <Button
                    variant={isActive ? "default" : "ghost"}
                    className={`
                      flex items-center space-x-2 px-4 py-2
                      ${isActive 
                        ? "bg-primary text-primary-foreground shadow-corporate-sm" 
                        : "text-muted-foreground hover:text-foreground hover:bg-card-hover"
                      }
                      transition-all duration-300
                    `}
                  >
                    <Icon className="h-4 w-4" />
                    <span>{item.label}</span>
                  </Button>
                </Link>
              );
            })}
          </div>

          {/* Auth Section */}
          <div className="flex items-center space-x-3">
            {isAuthenticated ? (
              <div className="flex items-center space-x-3">
                <Link to="/profile">
                  <Button
                    variant="ghost"
                    size="sm"
                    className="flex items-center space-x-2 text-muted-foreground hover:text-foreground"
                  >
                    <User className="h-4 w-4" />
                    <span className="hidden sm:inline">Profile</span>
                  </Button>
                </Link>
                <Button
                  variant="outline"
                  size="sm"
                  className="flex items-center space-x-2"
                  onClick={() => {
                    localStorage.removeItem('user');
                    window.location.href = '/login';
                  }}
                >
                  <LogOut className="h-4 w-4" />
                  <span className="hidden sm:inline">Logout</span>
                </Button>
              </div>
            ) : (
              <div className="flex items-center space-x-3">
                <Link to="/login">
                  <Button variant="ghost" size="sm">
                    Login
                  </Button>
                </Link>
                <Link to="/register">
                  <Button className="btn-corporate" size="sm">
                    Get Started
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;