import { useState } from "react";
import { Upload, FileImage, FileAudio, FileVideo, FileText, File, ChevronDown, Copy, CheckCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import Navigation from "@/components/Navigation";

const fileTypeOptions = [
  { value: "image", label: "Image", icon: FileImage, description: "JPG, PNG, GIF, WebP" },
  { value: "audio", label: "Audio", icon: FileAudio, description: "MP3, WAV, M4A" },
  { value: "video", label: "Video", icon: FileVideo, description: "MP4, AVI, MOV" },
  { value: "pdf", label: "PDF/Text", icon: FileText, description: "PDF, TXT, DOC" },
  { value: "other", label: "Other", icon: File, description: "Other file types" },
];

const Home = () => {
  const [selectedFileType, setSelectedFileType] = useState<string>("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);
  const [summary, setSummary] = useState<string>("");
  const [isCopied, setIsCopied] = useState(false);
  const { toast } = useToast();

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      setSelectedFile(file);
    }
  };

  const getAcceptString = () => {
    switch (selectedFileType) {
      case 'image':
        return 'image/*';
      case 'audio':
        return 'audio/*';
      case 'video':
        return 'video/*';
      case 'pdf':
        return '.pdf,.txt,.doc,.docx';
      case 'other':
        return '*';
      default:
        return '';
    }
  };

  const handleUpload = async () => {
    if (!selectedFile || !selectedFileType) {
      toast({
        title: "Missing Information",
        description: "Please select both a file and file type.",
        variant: "destructive",
      });
      return;
    }

    setIsProcessing(true);
    setSummary(""); // Clear previous summary
    
    /* 
     * ==========================================
     * CUSTOMIZE AI PROMPTS HERE FOR EACH MEDIA TYPE
     * ==========================================
     * 
     * When you integrate with a real AI backend, replace the mock summaries below
     * with actual API calls. Each case represents a different media type with its
     * own prompt strategy:
     * 
     * - IMAGE: Vision analysis prompts for object detection, scene understanding
     * - AUDIO: Transcription + summarization prompts for speech-to-text
     * - VIDEO: Combined vision + audio analysis prompts
     * - PDF: Document parsing + text summarization prompts
     * - OTHER: General file analysis prompts
     * 
     * Example structure for AI integration:
     * 
     * switch (selectedFileType) {
     *   case "image":
     *     prompt = "Analyze this image and describe...";
     *     const imageResult = await callAIAPI(selectedFile, prompt);
     *     break;
     *   case "audio":
     *     prompt = "Transcribe this audio and summarize key points...";
     *     const audioResult = await callAIAPI(selectedFile, prompt);
     *     break;
     *   // ... etc
     * }
     */
    
    // Mock processing - replace with actual backend integration
    setTimeout(() => {
      // Generate mock summary based on file type
      let mockSummary = "";
      
      switch (selectedFileType) {
        case "image":
          // TODO: Replace with your IMAGE analysis prompt
          mockSummary = `Image Analysis Summary:\n\nCategory: Human\n\nThis image shows a professional setting with several people in business attire. The main subject appears to be presenting to a group, likely in a conference room or meeting space. The lighting is bright and professional, suggesting this is a corporate environment. Key elements include modern office furniture, presentation materials, and professional dress code. The composition indicates this is likely a business meeting, training session, or corporate presentation.`;
          break;
          
        case "audio":
          // TODO: Replace with your AUDIO transcription + summarization prompt
          mockSummary = `Audio Transcription Summary:\n\nDuration: 15 minutes 32 seconds\n\nThis audio recording contains a team meeting discussion focusing on quarterly project updates and budget allocation. Key points discussed include:\n\n• Project milestone achievements and upcoming deadlines\n• Resource allocation for Q4 initiatives\n• Team performance metrics and improvement strategies\n• Client feedback integration and action items\n\nMain decisions made: Extend project timeline by 2 weeks, hire additional developer, and implement new quality assurance protocols. Next meeting scheduled for next Tuesday to review progress.`;
          break;
          
        case "video":
          // TODO: Replace with your VIDEO analysis prompt (frame + audio analysis)
          mockSummary = `Video Analysis Summary:\n\nDuration: 8 minutes 45 seconds\n\nFrame-by-frame Analysis:\nThis product demonstration video showcases a new software interface with multiple feature highlights. The video includes screen recordings, presenter commentary, and feature demonstrations.\n\nAudio Analysis:\nThe presenter discusses key features including improved user experience, faster performance (40% speed increase), and new integration capabilities with third-party services.\n\nOverall Summary:\nComprehensive product demo highlighting major updates, performance improvements, and user-friendly interface changes. Target audience appears to be existing customers and potential new users. Professional production quality with clear explanations of technical features.`;
          break;
          
        case "pdf":
          // TODO: Replace with your PDF/DOCUMENT parsing + summarization prompt
          mockSummary = `Document Summary:\n\nDocument Type: PDF Report\nPages: 24\n\nThis comprehensive business report covers quarterly performance analysis and strategic planning initiatives. Main sections include:\n\n1. Executive Summary: Overall company performance exceeded expectations with 15% revenue growth\n2. Market Analysis: Competitive landscape and emerging opportunities\n3. Financial Performance: Detailed breakdown of revenue streams and cost optimization\n4. Strategic Recommendations: Five key initiatives for next quarter\n\nKey Findings: Strong market position, successful product launches, and opportunities for expansion into new markets. Recommended actions include increased marketing spend and strategic partnerships.`;
          break;
          
        default:
          // TODO: Replace with your GENERAL file analysis prompt
          mockSummary = `File Analysis Summary:\n\nFile processed successfully using extractive summarization techniques. The content has been analyzed and key information extracted. Main themes identified include data processing workflows, technical specifications, and implementation guidelines.\n\nKey elements: Structured data format with clear hierarchical organization. Contains reference materials and procedural documentation. Suitable for technical review and implementation planning.\n\nRecommendations: Use as reference material for project planning and technical documentation. Consider regular updates to maintain accuracy and relevance.`;
      }
      
      setSummary(mockSummary);
      
      // Save to history in localStorage
      const historyItem = {
        id: Date.now().toString(),
        filename: selectedFile.name,
        fileType: selectedFileType.toUpperCase(),
        summary: mockSummary,
        createdAt: new Date().toISOString(),
        size: (selectedFile.size / 1024 / 1024).toFixed(1) + " MB"
      };
      
      const existingHistory = JSON.parse(localStorage.getItem('summaryHistory') || '[]');
      const updatedHistory = [historyItem, ...existingHistory];
      localStorage.setItem('summaryHistory', JSON.stringify(updatedHistory));
      
      toast({
        title: "Processing Complete!",
        description: `Your ${selectedFileType} file has been summarized successfully.`,
      });
      setIsProcessing(false);
    }, 3000);
  };

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(summary);
      setIsCopied(true);
      toast({
        title: "Copied!",
        description: "Summary has been copied to your clipboard.",
      });
      
      // Reset copy state after 2 seconds
      setTimeout(() => {
        setIsCopied(false);
      }, 2000);
    } catch (err) {
      toast({
        title: "Copy Failed",
        description: "Unable to copy text to clipboard.",
        variant: "destructive",
      });
    }
  };

  const getFileTypeIcon = (type: string) => {
    const option = fileTypeOptions.find(opt => opt.value === type);
    return option?.icon || File;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-secondary">
      <Navigation />
      
      <main className="container mx-auto px-4 py-12">
        {/* Hero Section */}
        <div className="text-center mb-12 fade-in">
          <h1 className="text-4xl md:text-6xl font-bold font-heading text-foreground mb-6">
            <span className="inline-block">
              SUMM<span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">A</span>R<span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">I</span>ZER
            </span>
            <br />
            <span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              Multimedia{" "}
            </span>
            Intelligence
          </h1>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto mb-8">
            Upload any media file and get intelligent, comprehensive summaries powered by advanced AI. 
            Perfect for content analysis, research, and quick understanding.
          </p>
        </div>

        {/* Upload Section */}
        <div className="max-w-4xl mx-auto">
          <Card className="card-corporate p-8 slide-up">
            <CardHeader className="text-center pb-8">
              <CardTitle className="text-2xl font-bold text-foreground">
                Upload Your File
              </CardTitle>
              <CardDescription className="text-lg text-muted-foreground">
                Select file type first, then upload your content for AI summarization
              </CardDescription>
            </CardHeader>
            
            <CardContent className="space-y-8">
              {/* File Type Selection */}
              <div>
                <label className="block text-sm font-medium text-foreground mb-3">
                  1. Select File Type
                </label>
                <Select value={selectedFileType} onValueChange={setSelectedFileType}>
                  <SelectTrigger className="w-full h-14 input-corporate">
                    <SelectValue placeholder="Choose the type of file you're uploading" />
                  </SelectTrigger>
                  <SelectContent className="bg-card border border-card-border">
                    {fileTypeOptions.map((option) => {
                      const Icon = option.icon;
                      return (
                        <SelectItem
                          key={option.value}
                          value={option.value}
                          className="hover:bg-card-hover cursor-pointer p-3"
                        >
                          <div className="flex items-center space-x-3">
                            <Icon className="h-5 w-5 text-primary" />
                            <div>
                              <div className="font-medium text-foreground">{option.label}</div>
                              <div className="text-sm text-muted-foreground">{option.description}</div>
                            </div>
                          </div>
                        </SelectItem>
                      );
                    })}
                  </SelectContent>
                </Select>
              </div>

              {/* File Upload Area */}
              <div>
                <label className="block text-sm font-medium text-foreground mb-3">
                  2. Upload Your File
                </label>
                <div 
                  className={`upload-zone p-12 text-center ${isDragOver ? 'border-primary bg-primary/5' : ''}`}
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                >
                  <input
                    type="file"
                    id="file-upload"
                    key={selectedFileType} // Force re-render when file type changes
                    className="hidden"
                    onChange={handleFileSelect}
                    accept={getAcceptString()}
                    disabled={!selectedFileType}
                  />
                  
                  {selectedFile ? (
                    <div className="space-y-4">
                      <div className="flex items-center justify-center">
                        {(() => {
                          const Icon = getFileTypeIcon(selectedFileType);
                          return <Icon className="h-16 w-16 text-primary" />;
                        })()}
                      </div>
                      <div>
                        <p className="text-lg font-medium text-foreground">{selectedFile.name}</p>
                        <p className="text-sm text-muted-foreground">
                          {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                        </p>
                      </div>
                      <Button
                        variant="outline"
                        onClick={() => setSelectedFile(null)}
                        className="mt-4"
                      >
                        Choose Different File
                      </Button>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      <div className="flex items-center justify-center">
                        <Upload className="h-16 w-16 text-muted-foreground" />
                      </div>
                      <div>
                        <p className="text-lg font-medium text-foreground mb-2">
                          {isDragOver ? "Drop your file here" : "Drag and drop your file here"}
                        </p>
                        <p className="text-sm text-muted-foreground mb-4">
                          or click to browse from your computer
                        </p>
                        <Button 
                          type="button" 
                          className="btn-secondary-corporate cursor-pointer"
                          disabled={!selectedFileType}
                          onClick={() => {
                            const fileInput = document.getElementById('file-upload') as HTMLInputElement;
                            fileInput?.click();
                          }}
                        >
                          {selectedFileType ? "Choose File" : "Select File Type First"}
                        </Button>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Process Button */}
              <div className="flex justify-center pt-4">
                <Button
                  onClick={handleUpload}
                  disabled={!selectedFile || !selectedFileType || isProcessing}
                  className="btn-corporate px-12 py-4 text-lg"
                >
                  {isProcessing ? "Processing..." : "Generate Summary"}
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Summary Display Section */}
          {summary && (
            <div className="max-w-4xl mx-auto mt-8 fade-in">
              <Card className="card-corporate">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-4">
                  <div>
                    <CardTitle className="text-2xl font-bold text-foreground">
                      AI Summary Results
                    </CardTitle>
                    <CardDescription className="text-base text-muted-foreground mt-1">
                      Generated summary for {selectedFile?.name}
                    </CardDescription>
                  </div>
                  <Button
                    onClick={copyToClipboard}
                    variant="outline"
                    className="flex items-center space-x-2"
                  >
                    {isCopied ? (
                      <>
                        <CheckCircle className="h-4 w-4 text-success" />
                        <span>Copied!</span>
                      </>
                    ) : (
                      <>
                        <Copy className="h-4 w-4" />
                        <span>Copy Text</span>
                      </>
                    )}
                  </Button>
                </CardHeader>
                <CardContent>
                  <div className="bg-muted rounded-lg p-6">
                    <pre className="whitespace-pre-wrap font-body text-sm leading-relaxed text-foreground">
                      {summary}
                    </pre>
                  </div>
                  
                  {/* Summary Stats */}
                  <div className="flex items-center justify-between mt-4 pt-4 border-t border-card-border">
                    <div className="flex items-center space-x-6 text-sm text-muted-foreground">
                      <div>
                        <span className="font-medium">File Type:</span> {selectedFileType.toUpperCase()}
                      </div>
                      <div>
                        <span className="font-medium">Size:</span> {selectedFile ? (selectedFile.size / 1024 / 1024).toFixed(2) + " MB" : "N/A"}
                      </div>
                      <div>
                        <span className="font-medium">Words:</span> {summary.split(" ").length}
                      </div>
                    </div>
                    <div className="text-sm text-muted-foreground">
                      Generated {new Date().toLocaleTimeString()}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {/* Features Grid */}
          <div className="grid md:grid-cols-3 gap-6 mt-12">
            {[
              {
                title: "Smart Image Analysis",
                description: "Categorizes images and provides contextual descriptions",
                icon: FileImage,
              },
              {
                title: "Audio Transcription",
                description: "Converts speech to text and summarizes key points",
                icon: FileAudio,
              },
              {
                title: "Video Processing",
                description: "Frame-by-frame analysis combined with audio insights",
                icon: FileVideo,
              },
            ].map((feature, index) => {
              const Icon = feature.icon;
              return (
                <Card key={index} className="card-feature scale-in">
                  <div className="flex items-center space-x-4 mb-4">
                    <div className="p-3 bg-gradient-to-r from-primary to-accent rounded-lg">
                      <Icon className="h-6 w-6 text-primary-foreground" />
                    </div>
                    <h3 className="text-lg font-semibold text-foreground">{feature.title}</h3>
                  </div>
                  <p className="text-muted-foreground">{feature.description}</p>
                </Card>
              );
            })}
          </div>
        </div>
      </main>
    </div>
  );
};

export default Home;