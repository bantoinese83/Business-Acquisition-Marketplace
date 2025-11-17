import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import Card from "@/components/ui/Card";
import Icon from "@/components/ui/Icon";

export default function HowItWorksPage() {
  const steps = [
    {
      step: "1",
      title: "Create Account",
      description: "Sign up as a buyer or seller and complete your profile",
      icon: "users" as const,
    },
    {
      step: "2",
      title: "Browse or List",
      description: "Find businesses that match your criteria or list your business for sale",
      icon: "search" as const,
    },
    {
      step: "3",
      title: "Connect",
      description: "Message sellers, ask questions, and negotiate terms securely",
      icon: "shield" as const,
    },
    {
      step: "4",
      title: "Complete",
      description: "Close the deal with escrow protection and expert support",
      icon: "check" as const,
    },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-grow py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">How It Works</h1>
            <p className="text-xl text-gray-600">
              Simple steps to buy or sell a business successfully
            </p>
          </div>

          <div className="space-y-8">
            {steps.map((item) => (
              <Card key={item.step} className="flex items-start gap-6">
                <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center flex-shrink-0">
                  <Icon name={item.icon} size={32} className="text-primary-600" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="bg-primary-600 text-white w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold">
                      {item.step}
                    </span>
                    <h2 className="text-2xl font-semibold text-gray-900">{item.title}</h2>
                  </div>
                  <p className="text-gray-600">{item.description}</p>
                </div>
              </Card>
            ))}
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}


