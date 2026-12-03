import {
  Activity,
  Ambulance,
  ArrowRight,
  Building2,
  Clock3,
  Droplet,
  HeartPulse,
  MapPin,
  Menu,
  ShieldCheck,
  PhoneCall,
  Truck,
  Users,
} from "lucide-react";

import "../App.css";

const services = [
  {
    icon: Ambulance,
    title: "Ambulance Assistance",
    description:
      "Request emergency ambulance support and track assigned vehicles in real time.",
    color: "red",
  },
  {
    icon: Building2,
    title: "Hospital Discovery",
    description:
      "Find nearby hospitals and explore available medical facilities.",
    color: "blue",
  },
  {
    icon: Droplet,
    title: "Blood Bank Network",
    description:
      "Discover blood bank resources and check locally managed availability.",
    color: "pink",
  },
  {
    icon: Truck,
    title: "Medical Logistics",
    description:
      "Coordinate essential medical supplies and emergency deliveries.",
    color: "green",
  },
];

const steps = [
  {
    number: "01",
    title: "Request Assistance",
    description: "Submit an emergency request through the AASRA platform.",
  },
  {
    number: "02",
    title: "Smart Dispatch",
    description: "The dispatch team coordinates the appropriate response.",
  },
  {
    number: "03",
    title: "Live Tracking",
    description: "Follow ambulance progress and receive status updates.",
  },
  {
    number: "04",
    title: "Reach Help",
    description: "Connect with the required medical support.",
  },
];

function App() {
  return (
    <div className="app">
      <header className="navbar">
        <a href="/" className="brand">
          <div className="brand-icon">
            <HeartPulse size={25} />
          </div>
          <div>
            <span className="brand-name">AASRA</span>
            <span className="brand-subtitle">Emergency Response Network</span>
          </div>
        </a>

        <nav className="nav-links">
          <a href="#home">Home</a>
          <a href="#services">Services</a>
          <a href="#how-it-works">How it works</a>
          <a href="#about">About</a>
        </nav>

        <div className="nav-actions">
          <a href="/login" className="login-link">
            Login
          </a>
          <a href="/signup" className="nav-button">
            Get Started <ArrowRight size={16} />
          </a>
        </div>

        <button className="mobile-menu" aria-label="Open menu">
          <Menu size={25} />
        </button>
      </header>

      <main>
        <section className="hero-section" id="home">
          <div className="hero-content">
            <div className="hero-label">
              <span className="pulse-dot"></span>
              SMART EMERGENCY RESPONSE PLATFORM
            </div>

            <h1>
              When Every
              <br />
              <span>Second Matters.</span>
              <br />
              Help Is Closer.
            </h1>

            <p className="hero-description">
              AASRA connects patients, ambulances, hospitals and medical
              resources through one coordinated emergency response platform.
            </p>

            <div className="hero-buttons">
              <a href="/signup" className="primary-button">
                Get Emergency Assistance
                <ArrowRight size={19} />
              </a>

              <a href="#services" className="secondary-button">
                Explore Services
              </a>
            </div>

            <div className="hero-trust">
              <ShieldCheck size={19} />
              <span>Connected care. Coordinated response.</span>
            </div>
          </div>

          <div className="hero-visual">
            <div className="visual-background"></div>

            <div className="medical-card">
              <div className="medical-card-header">
                <div>
                  <span className="small-label">AASRA NETWORK</span>
                  <h3>Emergency Response</h3>
                </div>
                <span className="live-indicator">
                  <span></span> LIVE CONCEPT
                </span>
              </div>

              <div className="map-placeholder">
                <div className="map-road road-one"></div>
                <div className="map-road road-two"></div>
                <div className="map-road road-three"></div>

                <div className="map-pin pin-one">
                  <Building2 size={20} />
                </div>

                <div className="map-pin pin-two">
                  <Ambulance size={21} />
                </div>

                <div className="map-pin pin-three">
                  <MapPin size={19} />
                </div>

                <div className="route-line"></div>
              </div>

              <div className="response-info">
                <div className="response-icon">
                  <Ambulance size={23} />
                </div>
                <div className="response-text">
                  <strong>Coordinated Assistance</strong>
                  <span>Ambulance and hospital coordination</span>
                </div>
                <ArrowRight size={19} className="response-arrow" />
              </div>
            </div>

            <div className="floating-card floating-top">
              <div className="floating-icon red-icon">
                <HeartPulse size={20} />
              </div>
              <div>
                <strong>Emergency Care</strong>
                <span>One connected platform</span>
              </div>
            </div>

            <div className="floating-card floating-bottom">
              <div className="floating-icon green-icon">
                <Activity size={20} />
              </div>
              <div>
                <strong>Live Coordination</strong>
                <span>Track response progress</span>
              </div>
            </div>
          </div>
        </section>

        <section className="features-strip">
          <div>
            <Clock3 size={23} />
            <span>Faster coordination</span>
          </div>
          <div>
            <MapPin size={23} />
            <span>Location-based assistance</span>
          </div>
          <div>
            <Users size={23} />
            <span>Connected medical network</span>
          </div>
          <div>
            <ShieldCheck size={23} />
            <span>Organized emergency response</span>
          </div>
        </section>

        <section className="services-section" id="services">
          <div className="section-heading">
            <span className="section-label">OUR SERVICES</span>
            <h2>
              Everything Connected.
              <br />
              <span>One Response Network.</span>
            </h2>
            <p>
              Bringing essential emergency and medical resources together
              through a unified platform.
            </p>
          </div>

          <div className="services-grid">
            {services.map((service) => {
              const Icon = service.icon;

              return (
                <article className="service-card" key={service.title}>
                  <div className={`service-icon ${service.color}`}>
                    <Icon size={27} />
                  </div>

                  <h3>{service.title}</h3>
                  <p>{service.description}</p>

                  <a href="/login" className="service-link">
                    Explore service <ArrowRight size={16} />
                  </a>
                </article>
              );
            })}
          </div>
        </section>

        <section className="workflow-section" id="how-it-works">
          <div className="section-heading">
            <span className="section-label">HOW AASRA WORKS</span>
            <h2>
              From Emergency
              <br />
              <span>To Assistance.</span>
            </h2>
            <p>
              A coordinated process designed to connect people with the
              resources they need.
            </p>
          </div>

          <div className="steps-grid">
            {steps.map((step) => (
              <article className="step-card" key={step.number}>
                <span className="step-number">{step.number}</span>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="about-section" id="about">
          <div className="about-icon">
            <HeartPulse size={36} />
          </div>

          <div className="about-content">
            <span className="section-label">ABOUT AASRA</span>
            <h2>Technology With a Purpose.</h2>
            <p>
              AASRA is designed to improve emergency medical coordination by
              connecting patients, dispatch teams, drivers, hospitals and
              medical resource providers through a common digital platform.
            </p>
          </div>

          <a href="/signup" className="about-button">
            Join AASRA <ArrowRight size={18} />
          </a>
        </section>

        <section className="emergency-banner">
          <div>
            <span className="banner-label">A CONNECTED RESPONSE NETWORK</span>
            <h2>Better Coordination. Better Preparedness.</h2>
            <p>
              Explore the AASRA platform and its emergency medical services.
            </p>
          </div>

          <a href="/signup" className="banner-button">
            Get Started <ArrowRight size={18} />
          </a>
        </section>
      </main>

      <footer className="footer">
        <a href="/" className="brand footer-brand">
          <div className="brand-icon">
            <HeartPulse size={24} />
          </div>
          <div>
            <span className="brand-name">AASRA</span>
            <span className="brand-subtitle">Emergency Response Network</span>
          </div>
        </a>

        <p>
          Connecting people with emergency medical resources.
        </p>

        <span className="copyright">
          © {new Date().getFullYear()} AASRA. All rights reserved.
        </span>
      </footer>

      <a href="/login" className="floating-emergency">
        <PhoneCall size={18} />
        Emergency Assistance
      </a>
    </div>
  );
}

export default App;
