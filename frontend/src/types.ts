export interface ReadingItem {
    id: number;
    title: string;
    type?: string;
    author?: string;
    status: string;
    rating?: number;
    url?: string;
    extra_data?: Record<string, any>;
}

export interface ReadingItemCreate {
    title: string;
    type?: string;
    author?: string;
    status?: string;
    rating?: number;
    url?: string;
    extra_data?: Record<string, any>;
}
