import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import Card from "@/components/ui/Card";

export default function ListingsPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-grow py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">Browse Business Listings</h1>
            <p className="text-lg text-gray-600">
              Discover businesses available for acquisition
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Placeholder for listings */}
            <Card>
              <div className="text-center py-12">
                <p className="text-gray-500">No listings available yet</p>
                <p className="text-sm text-gray-400 mt-2">
                  Check back soon for business listings
                </p>
              </div>
            </Card>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}


