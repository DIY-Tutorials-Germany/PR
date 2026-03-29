import Link from "next/link";

const FEATURES = [
  {
    title: "Attention Mapping",
    description:
      "Track where and when viewers pay attention. Identify drop-off points before they cost you conversions.",
  },
  {
    title: "Emotion Scoring",
    description:
      "Measure predicted emotional response at every moment. Find the moments that move people.",
  },
  {
    title: "Memory Encoding",
    description:
      "Predict how memorable your content will be. Ensure your brand sticks in the viewer's mind.",
  },
  {
    title: "A/B Brain Testing",
    description:
      "Compare two versions side-by-side with cognitive metrics. Know which version wins before you spend.",
  },
  {
    title: "Decision Scoring",
    description:
      "Measure how effectively your content drives decision intent right before the call-to-action.",
  },
  {
    title: "AI Recommendations",
    description:
      "Get specific, actionable suggestions to optimize your content based on cognitive simulation data.",
  },
];

const PRICING = [
  {
    name: "Starter",
    price: "29",
    analyses: "10",
    features: ["Video analysis", "Core scores", "Basic recommendations"],
  },
  {
    name: "Pro",
    price: "99",
    analyses: "100",
    features: [
      "All content types",
      "A/B testing",
      "Full timeline data",
      "CSV export",
    ],
    popular: true,
  },
  {
    name: "Agency",
    price: "299",
    analyses: "500",
    features: [
      "Multi-client projects",
      "Team seats",
      "White-label reports",
      "Priority support",
    ],
  },
  {
    name: "Enterprise",
    price: "Custom",
    analyses: "Unlimited",
    features: ["API access", "Custom integrations", "SLA", "Dedicated support"],
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Nav */}
      <nav className="border-b border-white/5 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-accent flex items-center justify-center">
              <span className="text-white text-xs font-bold">N</span>
            </div>
            <span className="font-semibold">Neurolytics</span>
          </div>
          <div className="flex items-center gap-4">
            <Link
              href="/login"
              className="text-sm text-text-secondary hover:text-text-primary transition"
            >
              Login
            </Link>
            <Link
              href="/register"
              className="text-sm bg-accent hover:bg-accent-hover text-white px-4 py-1.5 rounded-lg transition"
            >
              Try Free Beta
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="pt-24 pb-20 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-5xl font-bold leading-tight mb-6">
            Know what works in the brain
            <br />
            <span className="text-accent">before you publish</span>
          </h1>
          <p className="text-xl text-text-secondary max-w-2xl mx-auto mb-10">
            Predictive cognitive simulation for marketing content. Analyze
            videos, audio, and text to optimize attention, emotion, and
            conversion — powered by AI neural response modeling.
          </p>
          <div className="flex gap-4 justify-center">
            <Link
              href="/register"
              className="bg-accent hover:bg-accent-hover text-white px-8 py-3 rounded-xl font-medium transition text-lg"
            >
              Try Free Beta
            </Link>
            <a
              href="#features"
              className="border border-white/10 hover:border-accent/50 text-text-primary px-8 py-3 rounded-xl font-medium transition text-lg"
            >
              Learn More
            </a>
          </div>
          <p className="text-sm text-text-secondary mt-6">
            Join 500+ marketers on the waitlist
          </p>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 px-6 bg-bg-secondary/50">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center mb-4">
            Cognitive Insights at Every Level
          </h2>
          <p className="text-text-secondary text-center mb-12 max-w-xl mx-auto">
            AI-based neural response modeling gives you metrics that no
            traditional analytics tool can provide.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURES.map((feature) => (
              <div key={feature.title} className="glass-card p-6">
                <h3 className="font-semibold mb-2 text-accent">
                  {feature.title}
                </h3>
                <p className="text-sm text-text-secondary">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center mb-4">
            Simple, Transparent Pricing
          </h2>
          <p className="text-text-secondary text-center mb-12">
            Start free during beta. Scale as you grow.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {PRICING.map((plan) => (
              <div
                key={plan.name}
                className={`glass-card p-6 flex flex-col ${plan.popular ? "ring-2 ring-accent" : ""}`}
              >
                {plan.popular && (
                  <span className="text-xs text-accent font-medium mb-2">
                    Most Popular
                  </span>
                )}
                <h3 className="text-lg font-semibold">{plan.name}</h3>
                <div className="mt-3 mb-1">
                  {plan.price === "Custom" ? (
                    <span className="text-3xl font-bold">Custom</span>
                  ) : (
                    <>
                      <span className="text-3xl font-bold font-mono">
                        &euro;{plan.price}
                      </span>
                      <span className="text-text-secondary text-sm">/mo</span>
                    </>
                  )}
                </div>
                <p className="text-xs text-text-secondary mb-4">
                  {plan.analyses} analyses/month
                </p>
                <ul className="space-y-2 flex-1 mb-6">
                  {plan.features.map((f) => (
                    <li
                      key={f}
                      className="text-sm text-text-secondary flex items-start gap-2"
                    >
                      <span className="text-accent mt-0.5">&#10003;</span>
                      {f}
                    </li>
                  ))}
                </ul>
                <Link
                  href="/register"
                  className={`w-full py-2 rounded-lg text-center text-sm font-medium transition ${
                    plan.popular
                      ? "bg-accent hover:bg-accent-hover text-white"
                      : "border border-white/10 hover:border-accent/50 text-text-primary"
                  }`}
                >
                  Get Started
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/5 py-8 px-6">
        <div className="max-w-6xl mx-auto flex items-center justify-between text-xs text-text-secondary">
          <span>&copy; 2026 Neurolytics. Predictive cognitive simulation.</span>
          <span>
            Powered by AI neural response modeling. Not real brain decoding.
          </span>
        </div>
      </footer>
    </div>
  );
}
