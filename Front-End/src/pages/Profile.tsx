import { useState, useEffect } from "react";
import { User, FileText, Calendar, Download, Trash2, Eye } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import Navigation from "@/components/Navigation";

interface SummaryHistory {
  id: string;
  filename: string;
  fileType: string;
  summary: string;
  createdAt: string;
  size: string;
}

const Profile = () => {
  const [user, setUser] = useState<any>(null);
  const [summaryHistory, setSummaryHistory] = useState<SummaryHistory[]>([]);
  const [selectedSummary, setSelectedSummary] = useState<SummaryHistory | null>(null);

  // Load user data and summary history from localStorage
  useEffect(() => {
    const userData = localStorage.getItem('user');
    if (userData) {
      setUser(JSON.parse(userData));
    }

    // Load actual summary history from localStorage
    const savedHistory = localStorage.getItem('summaryHistory');
    if (savedHistory) {
      setSummaryHistory(JSON.parse(savedHistory));
    }
    // If no saved history, summaryHistory remains empty array []
  }, []);

  const deleteSummary = (id: string) => {
    const updatedHistory = summaryHistory.filter(item => item.id !== id);
    setSummaryHistory(updatedHistory);
    // Save updated history to localStorage
    localStorage.setItem('summaryHistory', JSON.stringify(updatedHistory));
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getFileTypeColor = (type: string) => {
    switch (type.toLowerCase()) {
      case 'pdf': return 'bg-red-100 text-red-800';
      case 'audio': return 'bg-green-100 text-green-800';
      case 'video': return 'bg-blue-100 text-blue-800';
      case 'image': return 'bg-purple-100 text-purple-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-background to-secondary">
        <Navigation />
        <div className="container mx-auto px-4 py-12 text-center">
          <p className="text-xl text-muted-foreground">Please log in to view your profile.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-secondary">
      <Navigation />
      
      <main className="container mx-auto px-4 py-12">
        {/* Profile Header */}
        <div className="max-w-4xl mx-auto">
          <Card className="card-corporate p-8 mb-8 fade-in">
            <div className="flex items-center space-x-6">
              <div className="p-4 bg-gradient-to-r from-primary to-accent rounded-full">
                <User className="h-12 w-12 text-primary-foreground" />
              </div>
              <div className="flex-1">
                <h1 className="text-3xl font-bold font-heading text-foreground mb-2">
                  Welcome back, {user.userId}
                </h1>
                <p className="text-lg text-muted-foreground">
                  Your multimedia summarization dashboard
                </p>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-primary">{summaryHistory.length}</div>
                <div className="text-sm text-muted-foreground">Files Processed</div>
              </div>
            </div>
          </Card>

          {/* Summary History */}
          <div className="slide-up">
            <div className="mb-6">
              <h2 className="text-2xl font-bold font-heading text-foreground">
                Summary History
              </h2>
            </div>

            {summaryHistory.length === 0 ? (
              <Card className="card-corporate p-12 text-center">
                <FileText className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-foreground mb-2">
                  No summaries yet
                </h3>
                <p className="text-muted-foreground">
                  Upload your first file to see your summary history here.
                </p>
              </Card>
            ) : (
              <div className="space-y-4">
                {summaryHistory.map((item, index) => (
                  <Card key={item.id} className="card-corporate hover:shadow-corporate-hover transition-all duration-300">
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3 mb-3">
                            <FileText className="h-5 w-5 text-primary" />
                            <h3 className="text-lg font-semibold text-foreground">
                              {item.filename}
                            </h3>
                            <Badge className={getFileTypeColor(item.fileType)}>
                              {item.fileType}
                            </Badge>
                            <span className="text-sm text-muted-foreground">
                              {item.size}
                            </span>
                          </div>
                          
                          <p className="text-muted-foreground mb-4 leading-relaxed">
                            {item.summary.length > 200 
                              ? `${item.summary.substring(0, 200)}...` 
                              : item.summary
                            }
                          </p>
                          
                          <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                            <div className="flex items-center space-x-1">
                              <Calendar className="h-4 w-4" />
                              <span>{formatDate(item.createdAt)}</span>
                            </div>
                          </div>
                        </div>
                        
                        <div className="flex items-center space-x-2 ml-4">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setSelectedSummary(item)}
                            className="flex items-center space-x-1"
                          >
                            <Eye className="h-4 w-4" />
                            <span>View</span>
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => deleteSummary(item.id)}
                            className="flex items-center space-x-1 text-destructive hover:text-destructive"
                          >
                            <Trash2 className="h-4 w-4" />
                            <span>Delete</span>
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Modal for viewing full summary */}
        {selectedSummary && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <Card className="card-corporate max-w-2xl w-full max-h-[80vh] overflow-y-auto">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>{selectedSummary.filename}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setSelectedSummary(null)}
                  >
                    ×
                  </Button>
                </CardTitle>
                <CardDescription>
                  {formatDate(selectedSummary.createdAt)} • {selectedSummary.size}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="prose prose-gray max-w-none">
                  <p className="text-foreground leading-relaxed whitespace-pre-wrap">
                    {selectedSummary.summary}
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </main>
    </div>
  );
};

export default Profile;