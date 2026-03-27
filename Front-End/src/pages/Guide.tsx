import { useState } from "react";
import { ChevronRight, Upload, FileImage, FileAudio, FileVideo, FileText, Settings, Eye, Download } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import Navigation from "@/components/Navigation";

const Guide = () => {
  const [activeSection, setActiveSection] = useState(0);

  const guideSteps = [
    {
      title: "Getting Started",
      icon: Settings,
      description: "Set up your account and understand the basics",
      content: {
        overview: "Welcome to SUMMARIZER! This comprehensive guide will walk you through every feature and help you get the most out of our multimedia summarization platform.",
        steps: [
          "Create an account using the 'Get Started' button",
          "Choose a unique User ID and secure password",
          "Verify your account and log in",
          "Explore the clean, intuitive dashboard"
        ]
      }
    },
    {
      title: "File Upload Process",
      icon: Upload,
      description: "Learn how to upload and prepare files for processing",
      content: {
        overview: "Our streamlined upload process ensures your files are processed efficiently and accurately. Follow these steps for best results.",
        steps: [
          "Select your file type from the dropdown menu first",
          "Click the upload area or drag and drop your file",
          "Review file details and ensure correct file type selection",
          "Click 'Generate Summary' to start processing"
        ],
        tips: [
          "Always select the correct file type for optimal results",
          "Supported file sizes up to 100MB",
          "Multiple formats supported per category"
        ]
      }
    },
    {
      title: "Image Summarization",
      icon: FileImage,
      description: "Understand how our AI processes and categorizes images",
      content: {
        overview: "Our advanced computer vision technology automatically categorizes images into 10 distinct categories and provides detailed contextual descriptions.",
        categories: [
          { name: "Human", description: "People, portraits, groups" },
          { name: "Animal", description: "Wildlife, pets, fauna" },
          { name: "Scenery/Nature", description: "Landscapes, natural environments" },
          { name: "Building/Architecture", description: "Structures, buildings, urban scenes" },
          { name: "Food", description: "Meals, ingredients, culinary items" },
          { name: "Object/Product", description: "Items, tools, manufactured goods" },
          { name: "Document/Text", description: "Text-heavy images, documents" },
          { name: "Art/Painting/Drawing", description: "Artistic works, creative content" },
          { name: "Vehicle/Transport", description: "Cars, planes, transportation" },
          { name: "Mixed/Others", description: "Complex scenes, uncategorized content" }
        ],
        steps: [
          "Upload your image file",
          "AI automatically detects and categorizes the content",
          "Receive detailed description based on category",
          "View contextual analysis and key elements"
        ]
      }
    },
    {
      title: "Audio Processing",
      icon: FileAudio,
      description: "Transform audio content into readable summaries",
      content: {
        overview: "Using OpenAI's Whisper technology, we convert speech to text and then summarize the key points using advanced AI.",
        steps: [
          "Upload audio files (MP3, WAV, M4A supported)",
          "Whisper transcribes speech to text accurately",
          "Gemini AI analyzes transcript for key themes",
          "Receive structured summary highlighting important points"
        ],
        bestPractices: [
          "Clear audio quality improves transcription accuracy",
          "Minimize background noise when possible",
          "Longer recordings may take more time to process",
          "Multiple speakers are supported"
        ]
      }
    },
    {
      title: "Video Analysis",
      icon: FileVideo,
      description: "Comprehensive video processing with frame and audio analysis",
      content: {
        overview: "Our unique decision-tree approach combines frame-by-frame visual analysis with audio transcription for complete video understanding.",
        process: [
          "Video is split into key frames for analysis",
          "Each frame receives individual AI description",
          "Audio track is separately transcribed and summarized",
          "Both analyses are combined into comprehensive summary"
        ],
        steps: [
          "Upload video file (MP4, AVI, MOV supported)",
          "Frame extraction and individual analysis begins",
          "Audio separation and transcription occurs simultaneously",
          "Final synthesis creates complete video summary"
        ]
      }
    },
    {
      title: "Managing Your Results",
      icon: Eye,
      description: "View, organize, and export your summarization history",
      content: {
        overview: "Your Profile page provides complete access to all processed files, summaries, and management tools.",
        features: [
          "Complete history of all processed files",
          "Full summary viewing with original filename",
          "File type categorization and metadata",
          "Date and time stamps for organization"
        ],
        actions: [
          "Click 'View' to see complete summary text",
          "Use 'Delete' to remove unwanted entries",
          "Export summaries for external use",
          "Search and filter through your history"
        ]
      }
    }
  ];

  const fileTypes = [
    { type: "Images", formats: "JPG, PNG, GIF, WebP, HEIC", maxSize: "25MB" },
    { type: "Audio", formats: "MP3, WAV, M4A, FLAC", maxSize: "100MB" },
    { type: "Video", formats: "MP4, AVI, MOV, WMV", maxSize: "500MB" },
    { type: "Documents", formats: "PDF, TXT, DOC, DOCX", maxSize: "50MB" },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-secondary">
      <Navigation />
      
      <main className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="max-w-6xl mx-auto text-center mb-12 fade-in">
          <h1 className="text-4xl md:text-6xl font-bold font-heading text-foreground mb-6">
            User
            <span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              {" "}Guide
            </span>
          </h1>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
            Master SUMMARIZER with our comprehensive step-by-step guide. Learn how to get the most 
            out of our multimedia summarization platform.
          </p>
        </div>

        <div className="max-w-6xl mx-auto">
          <div className="grid lg:grid-cols-4 gap-8">
            {/* Navigation Sidebar */}
            <div className="lg:col-span-1">
              <Card className="card-corporate p-4 sticky top-8">
                <CardHeader className="pb-4">
                  <CardTitle className="text-lg">Guide Sections</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <nav className="space-y-2">
                    {guideSteps.map((step, index) => {
                      const Icon = step.icon;
                      return (
                        <button
                          key={index}
                          onClick={() => setActiveSection(index)}
                          className={`
                            w-full flex items-center space-x-3 p-3 rounded-lg text-left transition-all duration-300
                            ${activeSection === index 
                              ? "bg-primary text-primary-foreground shadow-corporate-sm" 
                              : "hover:bg-card-hover text-muted-foreground hover:text-foreground"
                            }
                          `}
                        >
                          <Icon className="h-5 w-5 flex-shrink-0" />
                          <div className="flex-1 min-w-0">
                            <div className="text-sm font-medium truncate">
                              {step.title}
                            </div>
                          </div>
                          <ChevronRight className="h-4 w-4 flex-shrink-0" />
                        </button>
                      );
                    })}
                  </nav>
                </CardContent>
              </Card>
            </div>

            {/* Main Content */}
            <div className="lg:col-span-3">
              <Card className="card-corporate slide-up">
                <CardHeader className="pb-6">
                  <div className="flex items-center space-x-3">
                    {(() => {
                      const Icon = guideSteps[activeSection].icon;
                      return <Icon className="h-8 w-8 text-primary" />;
                    })()}
                    <div>
                      <CardTitle className="text-2xl">{guideSteps[activeSection].title}</CardTitle>
                      <CardDescription className="text-base mt-1">
                        {guideSteps[activeSection].description}
                      </CardDescription>
                    </div>
                  </div>
                </CardHeader>

                <CardContent className="space-y-6">
                  {/* Overview */}
                  <div>
                    <h3 className="text-lg font-semibold text-foreground mb-3">Overview</h3>
                    <p className="text-muted-foreground leading-relaxed">
                      {guideSteps[activeSection].content.overview}
                    </p>
                  </div>

                  {/* Steps */}
                  {guideSteps[activeSection].content.steps && (
                    <div>
                      <h3 className="text-lg font-semibold text-foreground mb-3">Step-by-Step Process</h3>
                      <div className="space-y-3">
                        {guideSteps[activeSection].content.steps.map((step, index) => (
                          <div key={index} className="flex items-start space-x-3">
                            <div className="flex-shrink-0 w-6 h-6 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-sm font-semibold mt-0.5">
                              {index + 1}
                            </div>
                            <p className="text-muted-foreground">{step}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Categories (for Image section) */}
                  {guideSteps[activeSection].content.categories && (
                    <div>
                      <h3 className="text-lg font-semibold text-foreground mb-3">Image Categories</h3>
                      <div className="grid md:grid-cols-2 gap-3">
                        {guideSteps[activeSection].content.categories.map((category, index) => (
                          <div key={index} className="flex items-center space-x-3 p-3 bg-card-hover rounded-lg">
                            <Badge variant="outline" className="shrink-0">{category.name}</Badge>
                            <span className="text-sm text-muted-foreground">{category.description}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Tips */}
                  {guideSteps[activeSection].content.tips && (
                    <div>
                      <h3 className="text-lg font-semibold text-foreground mb-3">Pro Tips</h3>
                      <div className="bg-accent/10 rounded-lg p-4">
                        <ul className="space-y-2">
                          {guideSteps[activeSection].content.tips.map((tip, index) => (
                            <li key={index} className="flex items-start space-x-2">
                              <div className="w-2 h-2 bg-accent rounded-full mt-2 flex-shrink-0"></div>
                              <span className="text-muted-foreground">{tip}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  )}

                  {/* Best Practices */}
                  {guideSteps[activeSection].content.bestPractices && (
                    <div>
                      <h3 className="text-lg font-semibold text-foreground mb-3">Best Practices</h3>
                      <div className="bg-primary/10 rounded-lg p-4">
                        <ul className="space-y-2">
                          {guideSteps[activeSection].content.bestPractices.map((practice, index) => (
                            <li key={index} className="flex items-start space-x-2">
                              <div className="w-2 h-2 bg-primary rounded-full mt-2 flex-shrink-0"></div>
                              <span className="text-muted-foreground">{practice}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  )}

                  {/* Process (for Video section) */}
                  {guideSteps[activeSection].content.process && (
                    <div>
                      <h3 className="text-lg font-semibold text-foreground mb-3">How It Works</h3>
                      <div className="space-y-3">
                        {guideSteps[activeSection].content.process.map((process, index) => (
                          <div key={index} className="flex items-start space-x-3">
                            <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-r from-primary to-accent text-primary-foreground rounded-full flex items-center justify-center text-sm font-semibold">
                              {index + 1}
                            </div>
                            <p className="text-muted-foreground pt-1">{process}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Features/Actions */}
                  {(guideSteps[activeSection].content.features || guideSteps[activeSection].content.actions) && (
                    <div className="grid md:grid-cols-2 gap-6">
                      {guideSteps[activeSection].content.features && (
                        <div>
                          <h3 className="text-lg font-semibold text-foreground mb-3">Features</h3>
                          <ul className="space-y-2">
                            {guideSteps[activeSection].content.features.map((feature, index) => (
                              <li key={index} className="flex items-start space-x-2">
                                <div className="w-2 h-2 bg-accent rounded-full mt-2 flex-shrink-0"></div>
                                <span className="text-muted-foreground">{feature}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                      
                      {guideSteps[activeSection].content.actions && (
                        <div>
                          <h3 className="text-lg font-semibold text-foreground mb-3">Available Actions</h3>
                          <ul className="space-y-2">
                            {guideSteps[activeSection].content.actions.map((action, index) => (
                              <li key={index} className="flex items-start space-x-2">
                                <div className="w-2 h-2 bg-primary rounded-full mt-2 flex-shrink-0"></div>
                                <span className="text-muted-foreground">{action}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Quick Reference */}
              <Card className="card-corporate mt-8">
                <CardHeader>
                  <CardTitle>Supported File Types & Limits</CardTitle>
                  <CardDescription>
                    Quick reference for file format compatibility and size restrictions
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-2 gap-4">
                    {fileTypes.map((type, index) => (
                      <div key={index} className="p-4 bg-card-hover rounded-lg">
                        <h4 className="font-semibold text-foreground mb-2">{type.type}</h4>
                        <p className="text-sm text-muted-foreground mb-1">Formats: {type.formats}</p>
                        <p className="text-sm text-muted-foreground">Max size: {type.maxSize}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default Guide;