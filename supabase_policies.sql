-- Creative Lens - Supabase Policies Setup
-- Run this script in your Supabase SQL Editor

-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE photographer_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE portfolio_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE availability ENABLE ROW LEVEL SECURITY;

-- Users table policies
CREATE POLICY "Users can view own profile" ON users
    FOR SELECT USING (auth.uid()::text = id);

CREATE POLICY "Users can update own profile" ON users
    FOR UPDATE USING (auth.uid()::text = id);

-- Photographer profiles policies
CREATE POLICY "Public can view approved profiles" ON photographer_profiles
    FOR SELECT USING (is_approved = true AND is_active = true);

CREATE POLICY "Users can manage own profile" ON photographer_profiles
    FOR ALL USING (auth.uid()::text = user_id);

CREATE POLICY "Admins can manage all profiles" ON photographer_profiles
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid()::text 
            AND users.user_type = 'admin'
        )
    );

-- Portfolio items policies
CREATE POLICY "Public can view portfolio items" ON portfolio_items
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM photographer_profiles 
            WHERE photographer_profiles.id = portfolio_items.profile_id 
            AND photographer_profiles.is_approved = true 
            AND photographer_profiles.is_active = true
        )
    );

CREATE POLICY "Photographers can manage own portfolio" ON portfolio_items
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM photographer_profiles 
            WHERE photographer_profiles.id = portfolio_items.profile_id 
            AND photographer_profiles.user_id = auth.uid()::text
        )
    );

-- Bookings policies
CREATE POLICY "Users can view own bookings" ON bookings
    FOR SELECT USING (client_id = auth.uid()::text OR photographer_id = auth.uid()::text);

CREATE POLICY "Clients can create bookings" ON bookings
    FOR INSERT WITH CHECK (client_id = auth.uid()::text);

CREATE POLICY "Users can update own bookings" ON bookings
    FOR UPDATE USING (client_id = auth.uid()::text OR photographer_id = auth.uid()::text);

CREATE POLICY "Admins can manage all bookings" ON bookings
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid()::text 
            AND users.user_type = 'admin'
        )
    );

-- Reviews policies
CREATE POLICY "Public can view reviews" ON reviews
    FOR SELECT USING (true);

CREATE POLICY "Clients can create reviews" ON reviews
    FOR INSERT WITH CHECK (
        client_id = auth.uid()::text AND
        EXISTS (
            SELECT 1 FROM bookings 
            WHERE bookings.id = reviews.booking_id 
            AND bookings.status = 'completed'
        )
    );

CREATE POLICY "Users can view own reviews" ON reviews
    FOR SELECT USING (client_id = auth.uid()::text OR photographer_id = auth.uid()::text);

-- Availability policies
CREATE POLICY "Public can view availability" ON availability
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM photographer_profiles 
            WHERE photographer_profiles.id = availability.profile_id 
            AND photographer_profiles.is_approved = true 
            AND photographer_profiles.is_active = true
        )
    );

CREATE POLICY "Photographers can manage own availability" ON availability
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM photographer_profiles 
            WHERE photographer_profiles.id = availability.profile_id 
            AND photographer_profiles.user_id = auth.uid()::text
        )
    );

-- Storage policies (run these in Storage > Policies section)
-- Note: These need to be created manually in the Storage interface

/*
Storage Policy 1: "Public can view portfolio images"
Operation: SELECT
Target roles: anon, authenticated
Expression: bucket_id = 'portfolio-images'

Storage Policy 2: "Authenticated users can upload"
Operation: INSERT
Target roles: authenticated
Expression: bucket_id = 'portfolio-images' AND auth.role() = 'authenticated'

Storage Policy 3: "Users can delete own files"
Operation: DELETE
Target roles: authenticated
Expression: bucket_id = 'portfolio-images' AND auth.uid()::text = (storage.foldername(name))[1]
*/

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_photographer_profiles_user_id ON photographer_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_photographer_profiles_approved ON photographer_profiles(is_approved, is_active);
CREATE INDEX IF NOT EXISTS idx_portfolio_items_profile_id ON portfolio_items(profile_id);
CREATE INDEX IF NOT EXISTS idx_bookings_client_id ON bookings(client_id);
CREATE INDEX IF NOT EXISTS idx_bookings_photographer_id ON bookings(photographer_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);
CREATE INDEX IF NOT EXISTS idx_reviews_photographer_id ON reviews(photographer_id);
CREATE INDEX IF NOT EXISTS idx_reviews_booking_id ON reviews(booking_id);
CREATE INDEX IF NOT EXISTS idx_availability_profile_id ON availability(profile_id);

-- Grant necessary permissions
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL FUNCTIONS IN SCHEMA public TO anon, authenticated;

-- Create a function to get user type
CREATE OR REPLACE FUNCTION get_user_type(user_id text)
RETURNS text AS $$
BEGIN
    RETURN (SELECT user_type FROM users WHERE id = user_id);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Create a function to check if user is admin
CREATE OR REPLACE FUNCTION is_admin(user_id text)
RETURNS boolean AS $$
BEGIN
    RETURN (SELECT user_type = 'admin' FROM users WHERE id = user_id);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

