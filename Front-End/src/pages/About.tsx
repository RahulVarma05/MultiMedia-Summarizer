import { Target, Award, Zap, Brain, Shield } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import Navigation from "@/components/Navigation";

const About = () => {
  const features = [
    {
      icon: Brain,
      title: "Advanced AI Technology",
      description: "Powered by Google's Gemini AI for accurate and contextual summarization across all media types."
    },
    {
      icon: Zap,
      title: "Lightning Fast",
      description: "Process files quickly with our optimized workflow and get summaries in seconds, not minutes."
    },
    {
      icon: Shield,
      title: "Secure & Private",
      description: "Your files are processed securely and never stored permanently on our servers."
    },
    {
      icon: Award,
      title: "Intelligent Categorization",
      description: "Smart image categorization and decision-tree video analysis for comprehensive insights."
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-secondary">
      <Navigation />
      
      <main className="container mx-auto px-4 py-12">
        {/* Hero Section */}
        <div className="max-w-4xl mx-auto text-center mb-16 fade-in">
          <h1 className="text-4xl md:text-6xl font-bold font-heading text-foreground mb-6">
            About{" "}
            <span className="inline-block">
              SUMM<span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">A</span>R<span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">I</span>ZER
            </span>
          </h1>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto leading-relaxed">
            We're revolutionizing how people consume and understand multimedia content through 
            cutting-edge artificial intelligence technology.
          </p>
        </div>

        {/* Mission Section */}
        <div className="max-w-6xl mx-auto mb-16">
          <Card className="card-corporate p-8 md:p-12 slide-up">
            <div className="grid md:grid-cols-2 gap-12 items-center">
              <div>
                <div className="flex items-center space-x-3 mb-6">
                  <Target className="h-8 w-8 text-primary" />
                  <h2 className="text-3xl font-bold font-heading text-foreground">Our Mission</h2>
                </div>
                <p className="text-lg text-muted-foreground leading-relaxed mb-6">
                  In today's information-rich world, we're drowning in content. Our mission is to help 
                  individuals and organizations quickly extract meaningful insights from any type of media—
                  whether it's documents, images, audio recordings, or videos.
                </p>
                <p className="text-lg text-muted-foreground leading-relaxed">
                  We believe that advanced AI should be accessible to everyone, not just tech giants. 
                  That's why we've built SUMMARIZER as an intuitive, powerful platform that democratizes 
                  access to sophisticated content analysis tools.
                </p>
              </div>
            </div>
          </Card>
        </div>

        {/* Features Grid */}
        <div className="max-w-6xl mx-auto mb-16">
          <h2 className="text-3xl font-bold font-heading text-foreground text-center mb-12">
            Why Choose SUMMARIZER?
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => {
              const Icon = feature.icon;
              return (
                <Card key={index} className="card-feature scale-in">
                  <div className="text-center">
                    <div className="inline-flex p-4 bg-gradient-to-r from-primary to-accent rounded-full mb-4">
                      <Icon className="h-8 w-8 text-primary-foreground" />
                    </div>
                    <h3 className="text-lg font-semibold text-foreground mb-3">
                      {feature.title}
                    </h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">
                      {feature.description}
                    </p>
                  </div>
                </Card>
              );
            })}
          </div>
        </div>

        {/* Technology Section */}
        <div className="max-w-6xl mx-auto">
          <Card className="card-corporate p-8 md:p-12">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold font-heading text-foreground mb-4">
                Powered by Cutting-Edge Technology
              </h2>
              <p className="text-lg text-muted-foreground max-w-3xl mx-auto leading-relaxed">
                Our platform leverages the latest advancements in artificial intelligence, 
                machine learning, and multimedia processing to deliver unparalleled accuracy and speed.
              </p>
            </div>
            
            <div className="grid md:grid-cols-2 gap-8 items-center">
              <div>
                <h3 className="text-xl font-semibold text-foreground mb-4">Core Technologies</h3>
                <ul className="space-y-3">
                  <li className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <span className="text-muted-foreground">Google Gemini AI for natural language processing</span>
                  </li>
                  <li className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-accent rounded-full"></div>
                    <span className="text-muted-foreground">OpenAI Whisper for audio transcription</span>
                  </li>
                  <li className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <span className="text-muted-foreground">Computer vision for image analysis</span>
                  </li>
                  <li className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-accent rounded-full"></div>
                    <span className="text-muted-foreground">Advanced video frame processing</span>
                  </li>
                  <li className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <span className="text-muted-foreground">Secure cloud infrastructure</span>
                  </li>
                </ul>
              </div>
            </div>
          </Card>
        </div>
      </main>
    </div>
  );
};

export default About;