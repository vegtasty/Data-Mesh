-- Create campaigns table
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id SERIAL PRIMARY KEY,
    campaign_name VARCHAR(255) NOT NULL,
    channel VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    budget DECIMAL(10, 2),
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create customer engagement table
CREATE TABLE IF NOT EXISTS customer_engagement (
    engagement_id SERIAL PRIMARY KEY,
    campaign_id INTEGER REFERENCES campaigns(campaign_id),
    customer_id INTEGER NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    engagement_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample campaigns
INSERT INTO campaigns (campaign_name, channel, start_date, end_date, budget, status) VALUES
('Spring Sale 2024', 'email', '2024-03-01', '2024-03-31', 5000.00, 'completed'),
('Social Media Boost', 'social', '2024-01-15', '2024-02-15', 8000.00, 'completed'),
('Summer Launch', 'email', '2024-06-01', '2024-06-30', 10000.00, 'active'),
('Google Ads Q1', 'search', '2024-01-01', '2024-03-31', 15000.00, 'completed'),
('Instagram Influencer', 'social', '2024-02-01', '2024-02-28', 12000.00, 'completed'),
('Newsletter Campaign', 'email', '2024-01-01', '2024-12-31', 3000.00, 'active'),
('Facebook Retargeting', 'social', '2024-03-15', '2024-04-15', 6000.00, 'active'),
('Product Launch Event', 'event', '2024-05-01', '2024-05-01', 20000.00, 'planned'),
('LinkedIn B2B Campaign', 'social', '2024-02-15', '2024-03-15', 7500.00, 'completed'),
('Holiday Special', 'email', '2024-12-01', '2024-12-25', 18000.00, 'planned');

-- Insert sample customer engagement data
INSERT INTO customer_engagement (campaign_id, customer_id, action_type, engagement_date) VALUES
-- Spring Sale Campaign (ID: 1)
(1, 1, 'open', '2024-03-02 10:15:00'),
(1, 1, 'click', '2024-03-02 10:16:30'),
(1, 1, 'conversion', '2024-03-02 10:25:00'),
(1, 2, 'open', '2024-03-03 14:20:00'),
(1, 3, 'open', '2024-03-03 09:45:00'),
(1, 3, 'click', '2024-03-03 09:47:00'),
(1, 4, 'open', '2024-03-05 16:30:00'),
(1, 5, 'open', '2024-03-06 11:10:00'),
(1, 5, 'click', '2024-03-06 11:12:00'),
(1, 5, 'conversion', '2024-03-06 11:20:00'),

-- Social Media Boost (ID: 2)
(2, 2, 'click', '2024-01-16 13:25:00'),
(2, 2, 'conversion', '2024-01-16 13:35:00'),
(2, 6, 'click', '2024-01-18 15:40:00'),
(2, 7, 'click', '2024-01-20 10:15:00'),
(2, 8, 'click', '2024-01-22 14:50:00'),
(2, 9, 'click', '2024-01-25 09:30:00'),
(2, 9, 'conversion', '2024-01-25 09:45:00'),
(2, 10, 'click', '2024-01-28 16:20:00'),

-- Google Ads Q1 (ID: 4)
(4, 3, 'click', '2024-01-10 11:05:00'),
(4, 3, 'conversion', '2024-01-10 11:15:00'),
(4, 4, 'click', '2024-01-15 14:30:00'),
(4, 6, 'click', '2024-01-20 10:45:00'),
(4, 7, 'click', '2024-02-01 13:20:00'),
(4, 7, 'conversion', '2024-02-01 13:30:00'),
(4, 8, 'click', '2024-02-10 15:10:00'),

-- Instagram Influencer (ID: 5)
(5, 5, 'click', '2024-02-05 12:00:00'),
(5, 5, 'conversion', '2024-02-05 12:10:00'),
(5, 9, 'click', '2024-02-08 14:25:00'),
(5, 10, 'click', '2024-02-12 16:40:00'),
(5, 1, 'click', '2024-02-15 10:30:00'),
(5, 2, 'click', '2024-02-18 11:15:00'),
(5, 3, 'click', '2024-02-20 13:50:00'),

-- Newsletter Campaign (ID: 6)
(6, 1, 'open', '2024-01-08 09:00:00'),
(6, 2, 'open', '2024-01-08 09:30:00'),
(6, 3, 'open', '2024-01-08 10:00:00'),
(6, 4, 'open', '2024-01-08 10:30:00'),
(6, 4, 'click', '2024-01-08 10:32:00'),
(6, 5, 'open', '2024-01-08 11:00:00'),
(6, 6, 'open', '2024-01-15 09:15:00'),
(6, 7, 'open', '2024-01-15 09:45:00'),
(6, 8, 'open', '2024-01-15 10:15:00'),
(6, 8, 'click', '2024-01-15 10:17:00'),
(6, 9, 'open', '2024-01-15 10:45:00'),
(6, 10, 'open', '2024-01-15 11:15:00'),

-- LinkedIn B2B Campaign (ID: 9)
(9, 6, 'click', '2024-02-16 14:00:00'),
(9, 6, 'conversion', '2024-02-16 14:15:00'),
(9, 8, 'click', '2024-02-20 11:30:00'),
(9, 10, 'click', '2024-02-25 15:45:00'),
(9, 10, 'conversion', '2024-02-25 16:00:00');

-- Create indexes for better query performance
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_campaigns_channel ON campaigns(channel);
CREATE INDEX idx_engagement_campaign_id ON customer_engagement(campaign_id);
CREATE INDEX idx_engagement_customer_id ON customer_engagement(customer_id);
CREATE INDEX idx_engagement_action_type ON customer_engagement(action_type);


