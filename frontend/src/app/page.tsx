import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import LinkButton from "@/components/ui/LinkButton";
import Icon from "@/components/ui/Icon";
import Card from "@/components/ui/Card";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      
      <main className="flex-grow">
        {/* Hero Section */}
        <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
            <div className="text-center">
              <h1 className="text-5xl md:text-6xl font-bold mb-6">
                Buy and Sell Businesses
                <span className="block text-primary-200">with Confidence</span>
              </h1>
              <p className="text-xl md:text-2xl mb-8 text-primary-100 max-w-3xl mx-auto">
                Connect buyers and sellers in a secure, transparent marketplace.
                Complete transactions with escrow protection and expert support.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <LinkButton
                  href="/register"
                  variant="primary"
                  size="lg"
                  className="bg-white text-primary-600 hover:bg-primary-50"
                >
                  Get Started Free
                </LinkButton>
                <LinkButton
                  href="/listings"
                  variant="outline"
                  size="lg"
                  className="border-white text-white hover:bg-white hover:text-primary-600"
                >
                  Browse Listings
                </LinkButton>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h2 className="text-4xl font-bold text-gray-900 mb-4">
                Why Choose BizAcquire?
              </h2>
              <p className="text-xl text-gray-600 max-w-2xl mx-auto">
                Everything you need to buy or sell a business successfully
              </p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              <Card className="text-center hover:shadow-lg transition-shadow">
                <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Icon name="shield" size={32} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900">Secure Transactions</h3>
                <p className="text-gray-600">
                  Escrow protection and secure document signing ensure your transaction is safe.
                </p>
              </Card>
              <Card className="text-center hover:shadow-lg transition-shadow">
                <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Icon name="search" size={32} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900">Advanced Search</h3>
                <p className="text-gray-600">
                  Find the perfect business with our powerful search and filtering tools.
                </p>
              </Card>
              <Card className="text-center hover:shadow-lg transition-shadow">
                <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Icon name="users" size={32} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900">Expert Support</h3>
                <p className="text-gray-600">
                  Get guidance from qualified buyers and verified sellers throughout the process.
                </p>
              </Card>
            </div>
          </div>
        </section>

        {/* How It Works Section */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h2 className="text-4xl font-bold text-gray-900 mb-4">
                How It Works
              </h2>
              <p className="text-xl text-gray-600 max-w-2xl mx-auto">
                Simple steps to buy or sell a business
              </p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
              {[
                { step: "1", title: "Create Account", desc: "Sign up as a buyer or seller" },
                { step: "2", title: "Browse or List", desc: "Find businesses or list yours" },
                { step: "3", title: "Connect", desc: "Message and negotiate securely" },
                { step: "4", title: "Complete", desc: "Close the deal with escrow protection" },
              ].map((item) => (
                <div key={item.step} className="text-center">
                  <div className="bg-primary-600 text-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                    {item.step}
                  </div>
                  <h3 className="text-lg font-semibold mb-2 text-gray-900">{item.title}</h3>
                  <p className="text-gray-600">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-primary-600 text-white">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <h2 className="text-4xl font-bold mb-4">Ready to Get Started?</h2>
            <p className="text-xl text-primary-100 mb-8">
              Join thousands of buyers and sellers making successful transactions
            </p>
            <LinkButton
              href="/register"
              variant="primary"
              size="lg"
              className="bg-white text-primary-600 hover:bg-primary-50"
            >
              Create Free Account
            </LinkButton>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
